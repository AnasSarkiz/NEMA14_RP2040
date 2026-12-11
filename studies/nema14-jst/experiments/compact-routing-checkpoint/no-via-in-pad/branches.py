"""Optimistic planar EP-to-barrel branches with released pads and holes fixed."""
import argparse
import hashlib
import heapq
import json
import math
from pathlib import Path
import runpy
import sys

import numpy as np
from shapely import intersects_xy
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union


def shortest(valid, source, target, grid):
    dist = np.full(valid.shape,np.inf)
    parent = {}
    queue = [(0.,j,i) for j,i in zip(*np.where(source & valid))]
    for _,j,i in queue:
        dist[j,i] = 0.
    heapq.heapify(queue)
    while queue:
        cost,j,i = heapq.heappop(queue)
        if cost != dist[j,i]:
            continue
        if target[j,i]:
            path = [(j,i)]
            while path[-1] in parent:
                path.append(parent[path[-1]])
            return list(reversed(path))
        for dj,di in ((0,1),(1,0),(0,-1),(-1,0),(1,1),(-1,-1),(1,-1),(-1,1)):
            jj,ii=j+dj,i+di
            if not (0<=jj<valid.shape[0] and 0<=ii<valid.shape[1] and valid[jj,ii]):
                continue
            if dj and di and not (valid[jj,i] and valid[j,ii]):
                continue
            c=cost+math.hypot(di,dj)*grid
            if c<dist[jj,ii]:
                parent[jj,ii]=(j,i)
                dist[jj,ii]=c
                heapq.heappush(queue,(c,jj,ii))
    return []


def main():
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('board',type=Path)
    args.add_argument('cam',type=Path)
    args.add_argument('--retain-tracks', action='store_true',
                      help='Retain foreign traces on all four layers during the spreader screen.')
    args.add_argument('--reopen-net', action='append', default=[],
                      help='Reopen traces only on this named net in the retained-tracks screen.')
    args.add_argument('--sheet-um', type=float, default=35.,
                      help='Effective outer copper thickness in the plane-spreading screen.')
    a=args.parse_args()
    if not math.isfinite(a.sheet_um) or a.sheet_um <= 0:
        args.error('sheet thickness must be finite and positive')
    sheet_mm = a.sheet_um / 1000
    raw=a.board.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='0e7449863e5407740acb5a84fd46737a9efc3897e27a60d0160880d9a1b551dd'
    sys.path.insert(0,str(Path('scripts').resolve()))
    from routing_geometry import resolve_copper_nets
    board=resolve_copper_nets(json.loads(raw))
    pad=runpy.run_path('scripts/inspect-copper.py')['pad_shape']
    artwork=runpy.run_path('experiments/compact-locality-routing/check-usb-bypass.py')['artwork']
    openings=unary_union([artwork(a.cam/f'{side}_{kind}.gbr') for side in ('F','B') for kind in ('Mask','Paste')])
    ports={e['source_port_id']:e for e in board if e['type']=='source_port'}
    pp={e['pcb_port_id']:ports[e['source_port_id']] for e in board if e['type']=='pcb_port' and e.get('source_port_id') in ports}
    gnd=next(e['subcircuit_connectivity_map_key'] for e in board if e.get('name')=='GND' and e['type']=='source_net')
    ep=next(pad(e) for e in board if e['type']=='pcb_smtpad' and 'pin29' in e['port_hints'] and pp.get(e.get('pcb_port_id'),{}).get('name')=='EP')
    x,y=ep.centroid.coords[0]; local=ep.buffer(5); via_barriers=[]; top=[]
    outline=Polygon([(p['x'],p['y']) for p in next(e['outline'] for e in board if e['type']=='pcb_board')])
    names = {e['subcircuit_connectivity_map_key']:e['name'] for e in board if e['type']=='source_net'}
    unknown = set(a.reopen_net) - set(names.values())
    if unknown or (a.reopen_net and not a.retain_tracks):
        args.error('reopen-net requires retained tracks and existing net names: '+str(unknown))
    tracks = []
    for e in board:
        t=e['type']
        if t == 'pcb_trace':
            if e.get('subcircuit_connectivity_map_key') == gnd:
                continue
            for start, end in zip(e['route'], e['route'][1:]):
                if start['route_type'] != 'wire' or end['route_type'] != 'wire' or start['layer'] != end['layer']:
                    continue
                line = LineString([(start['x'], start['y']), (end['x'], end['y'])])
                radius = max(start['width'], end['width']) / 2
                if line.distance(local) > radius + .45:
                    continue
                copper = line.buffer(radius)
                net = names.get(e.get('subcircuit_connectivity_map_key'), '<unresolved>')
                tracks.append((net, start['layer'], copper))
                if not a.retain_tracks or net in a.reopen_net:
                    continue
                via_barriers.append(copper.buffer(.30 + .15))
                if start['layer'] == 'top':
                    top.append(copper)
            continue
        if t not in ('pcb_smtpad','pcb_via','pcb_plated_hole','pcb_hole','pcb_keepout'):
            continue
        if t=='pcb_via' and e['pcb_via_id'] in ['compact_routed_via_187','compact_routed_via_192']:
            continue
        is_ground=pp.get(e.get('pcb_port_id'),{}).get('subcircuit_connectivity_map_key',e.get('subcircuit_connectivity_map_key'))==gnd
        if t=='pcb_keepout':
            g=Point(e['center']['x'], e['center']['y']).buffer(e['radius'])
        else:
            g=pad(e,t=='pcb_hole')
        if not g.intersects(local): continue
        if t in ('pcb_via','pcb_hole','pcb_plated_hole'):
            via_barriers.append(pad(e,True).buffer(.15+(.20 if t=='pcb_via' else .45)))
        if not is_ground:
            via_barriers.append(g.buffer(.30 if t=='pcb_keepout' else .45))
            if 'top' in e.get('layers',[e.get('layer','top')]): top.append(g)
    top_obstacles=unary_union(top)
    available=outline.buffer(-.55).intersection(local).difference(unary_union(via_barriers+[openings.intersection(local.buffer(1)).buffer(.375)]))
    step=.035; xx=np.arange(x-4.7,x+4.7,step); yy=np.arange(max(-15.45,y-4.7),y+4.7,step); X,Y=np.meshgrid(xx,yy)
    width=.35
    free=outline.buffer(-.25-width/2).difference(top_obstacles.buffer(.15+width/2+.005))
    goal=intersects_xy(available,X,Y); start=intersects_xy(ep.buffer(-.06),X,Y)
    ends=[]
    paths=[]
    for k in range(4):
        idx=shortest(intersects_xy(free,X,Y),start,goal,step)
        if not idx: break
        line=LineString([(xx[i],yy[j]) for j,i in idx])
        at=Point(line.coords[-1]); outside=line.difference(ep)
        print(f'{k+1}: barrel ({at.x:.4f},{at.y:.4f}), length outside EP {outside.length:.3f} mm, top foreign clearance {line.distance(top_obstacles)-width/2:.3f}, land/openings {at.distance(openings)-.30:.3f}')
        conflicts = sorted({net for net, layer, copper in tracks
                            if (layer=='top' and line.distance(copper) < width/2+.15)
                            or at.distance(copper) < .30+.15})
        print('  affected trace nets:', ', '.join(conflicts) or 'none')
        assert line.distance(top_obstacles) >= .15+width/2
        ends.append(at)
        paths.append(outside.length)
        free=free.difference(outside.buffer(width+.10))
        goal &= ~intersects_xy(at.buffer(.80),X,Y)
    # Copper-only model. Common isothermal EP and inner plane; barrel wall and external
    # traces are in series. No solder, FR4, spreading resistance, or parallel body paths.
    for copper,plating in ([(.035,.025),(.030,.020)] if paths else []):
        area=math.pi*((.15+plating)**2-.15**2)
        # First plane depth is an assumption pending actual stack. Model reference uses same barrels.
        aspect=np.array(paths)/(width*copper)+.20/area
        conductance=1/aspect
        weights=conductance/conductance.sum()
        base=2/(.20/area)
        print(f'top {copper:.3f}, barrel {plating:.3f} mm: shares {weights.round(3)}, '
              f'branch bank {17.24/conductance.sum()/1000:.3f} mOhm, '
              f'copper thermal resistance {1000/390/conductance.sum():.2f} K/W, direct-barrel reference {1000/390/base:.2f} K/W')

    # Most generous local all-top ground fill with foreign tracks reopened.
    # Bound both cases to the same copper domain; existing shunts cannot then
    # automatically inherit their Kelvin or power-net acceptance.
    from scipy.sparse import coo_matrix
    from scipy.sparse.linalg import spsolve
    domain=local.intersection(outline.buffer(-.25)).difference(top_obstacles.buffer(.15))
    # Optimistic bank: fill every reachable pocket with spaced 0.60 mm lands.
    # These are comparison terminals only, not tented/released drill coordinates.
    bank=list(ends)
    gx0,gy0=np.meshgrid(xx[::2],yy[::2])
    selected=intersects_xy(available,gx0,gy0)
    candidates=[Point(vx,vy) for vx,vy in zip(gx0[selected],gy0[selected])]
    for pt in sorted(candidates,key=lambda pt:pt.distance(ep)):
        if all(pt.distance(q) >= .85 for q in bank):
            bank.append(pt)
    for pitch in (.08,.04):
        gx,gy=np.meshgrid(np.arange(x-7,x+7,pitch),np.arange(y-7,y+7,pitch))
        occupied=intersects_xy(domain,gx,gy)
        from scipy.ndimage import label
        islands,_=label(occupied)
        drive=intersects_xy(ep,gx,gy)
        island=islands[drive & occupied][0]
        occupied=islands==island
        drive &= occupied
        jj,ii=np.where(occupied)
        ids=np.full(occupied.shape,-1); ids[jj,ii]=np.arange(len(jj))
        edges=[]
        for ax in (0,1):
            v=np.roll(ids,-1,axis=ax)
            mask=(ids>=0)&(v>=0)
            edges.append((ids[mask],v[mask]))
        source=drive[occupied]
        for title,locations in [('control',[Point(-3.567036,-12.388870),Point(-4.392036,-10.419870)]),
                                ('off-pad',ends),('optimistic bank',bank)]:
            # A potential via on another island cannot cool the exposed pad.
            locations = [pt for pt in locations if np.any(occupied &
                         (np.hypot(gx-pt.x,gy-pt.y) <= .30) &
                         (np.hypot(gx-pt.x,gy-pt.y) >= .15))]
            if not locations:
                print(f'{title}: no external terminal reachable on grid {pitch} mm')
                continue
            n=len(jj); row=[]; col=[]; val=[]
            def conduct(a,b,g):
                row.extend([a,b,a,b]); col.extend([a,b,b,a]); val.extend([g,g,-g,-g])
            for left,right in edges:
                for a,bv in zip(left,right):
                    conduct(a,bv,1.)
            # Ground terminals are a rigid contact over the full lands, except
            # drill bores. High contact conductance approximates an isothermal land.
            ring_area=math.pi*(.175**2-.15**2)
            barrel_g=ring_area/(.20*sheet_mm)
            for idx,pos in enumerate(locations):
                radius=np.hypot(gx[occupied]-pos.x,gy[occupied]-pos.y)
                for ix in np.where((radius<=.30)&(radius>=.15))[0]:
                    conduct(ix,n+idx,1000.)
                row.append(n+idx);col.append(n+idx);val.append(barrel_g)
            mat=coo_matrix((val,(row,col)),shape=(n+len(locations),)*2).tocsr()
            hot=np.r_[source,np.zeros(len(locations),dtype=bool)]
            cold=~hot
            volt=spsolve(mat[cold][:,cold],-mat[cold][:,hot].sum(axis=1).A1)
            currents=volt[-len(locations):]*barrel_g
            squares=1/currents.sum()
            print(f'{title} fill, {len(locations)} terminals, grid {pitch} mm, DC {squares*.01724/sheet_mm:.3f} mOhm, '
                  f'copper-only {squares*1000/(390*sheet_mm):.2f} K/W, shares {np.round(currents/currents.sum(),3)}')


if __name__=='__main__': main()
