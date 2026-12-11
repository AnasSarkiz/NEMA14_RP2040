"""Measure USBLC6 bypass witnesses in polarity-composed Gerbers and plated drills (mm)."""
import argparse
import hashlib
import itertools
import json
import math
import warnings
from pathlib import Path

import numpy as np
from gerbonara import ExcellonFile, GerberFile
from gerbonara.utils import MM
from shapely import contains_xy
from shapely.geometry import GeometryCollection, LineString, Point, Polygon, box
from shapely.ops import unary_union


def primitive(p):
    kind = type(p).__name__
    if kind == "Circle":
        return Point(p.x, p.y).buffer(p.r, quad_segs=64)
    if kind == "Line":
        return LineString([(p.x1, p.y1), (p.x2, p.y2)]).buffer(p.width/2, quad_segs=64)
    if kind == "Rectangle" and abs(p.rotation) < 1e-12:
        return box(p.x-p.w/2, p.y-p.h/2, p.x+p.w/2, p.y+p.h/2)
    if kind == "ArcPoly":
        return Polygon(p.approximate_arcs(max_error=.0001).outline if any(p.arc_centers) else p.outline)
    raise ValueError(kind)


def artwork(path, drill=False):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # The full CAM check separately audits parser warnings.
        data = (ExcellonFile if drill else GerberFile).open(path)
        layers = [(p.polarity_dark, primitive(p)) for o in data.objects for p in o.to_primitives(MM)]
    result = GeometryCollection()
    for dark, group in itertools.groupby(layers, key=lambda pair: pair[0]):
        geom = unary_union([g for _, g in group])
        result = result.union(geom) if dark else result.difference(geom)
    return result


def length_in_copper(copper, a, b, step=.035):
    """Length of a demonstrated path. A plane can support many other current distributions."""
    from skimage.graph import MCP_Geometric

    direct = LineString([a,b])
    for region in getattr(copper, "geoms", [copper]):
        if region.covers(Point(a)) and region.covers(Point(b)):
            break
    else:
        raise ValueError(f"Disconnected plotted endpoints {a} and {b}")
    if region.covers(direct):
        return direct.length
    area = region.intersection(direct.buffer(4))
    x0,y0,x1,y1 = area.bounds
    xs,ys = np.arange(x0,x1+step,step),np.arange(y0,y1+step,step)
    x,y = np.meshgrid(xs,ys)
    free = contains_xy(area, x, y)
    def closest(pt):
        rows,cols = np.where(free & (abs(x-pt[0])<.18) & (abs(y-pt[1])<.18))
        for j,i in sorted(zip(rows,cols), key=lambda p: math.dist(pt,(xs[p[1]],ys[p[0]]))):
            if area.covers(LineString([pt,(xs[i],ys[j])])):
                return j,i
        raise ValueError("No access to plotted endpoint")
    start,end = closest(a),closest(b)
    solver = MCP_Geometric(np.where(free,1.,np.inf))
    ds,_ = solver.find_costs([start],ends=[end])
    if not np.isfinite(ds[end]):
        raise ValueError("No continuous copper path on search grid")
    chain = [a]+[(xs[i],ys[j]) for j,i in solver.traceback(end)]+[b]
    path = [a]
    i = 0
    while i < len(chain)-1:
        for j in range(len(chain)-1,i,-1):
            if area.covers(LineString([chain[i],chain[j]])):
                path.append(chain[j]); i=j; break
        else:
            raise ValueError("Raster path crosses a plotted boundary")
    return LineString(path).length


def measure(board, plots, previous=False):
    native = json.loads(board.read_bytes())
    proof = json.loads((plots/'cam-readback.json').read_text())
    assert hashlib.sha256(board.read_bytes()).hexdigest() == proof['input_sha256']
    assert not proof['terminal_shorted_net_groups'] and not proof['drill_shape_or_position_mismatches']
    components = {r['source_component_id']:r['name'] for r in native if r['type']=='source_component'}
    ports = {r['source_port_id']:components[r['source_component_id']]+'.'+r['name'] for r in native if r['type']=='source_port'}
    xy = {ports[r['source_port_id']]:(r['x'],r['y']) for r in native if r['type']=='pcb_port' and r.get('source_port_id') in ports}
    top = artwork(plots/'F_Cu.gbr'); bottom = artwork(plots/'B_Cu.gbr'); inner = artwork(plots/'In1_Cu.gbr')
    drill = artwork(plots/'drill-L1-L4.drl',True)
    all_drills = drill.union(artwork(plots/'drill_npth.drl',True))
    g1,g2=xy['C_ESD.pin2'],xy['U_ESD.GND']
    v1,v2=xy['C_ESD.pin1'],xy['U_ESD.VBUS']
    def span(layer,a,b,barrels=()):
        # Extend a verified annulus to its axis for center-to-center path reporting.
        # Other drills remain voids. Vertical barrel length is reported separately.
        holes=all_drills
        for v in barrels:
            hit=[g for g in drill.geoms if g.covers(Point(v))]
            assert len(hit)==1 and abs(hit[0].area-math.pi*.15**2)<.0001
            assert layer.buffer(.00001).covers(hit[0].buffer(.055))
            holes=holes.difference(hit[0])
        return length_in_copper(layer.difference(holes),a,b)
    if previous:
        vc,ve=(.665,-10.555),(14.415,6.055)
        ground=[span(top,g1,vc,[vc]),span(inner,vc,ve,[vc,ve]),span(top,ve,g2,[ve])]
        island=next(r for r in top.geoms if r.covers(Point(v1)))
        assert not island.intersects(drill) and not island.covers(Point(v2))
        supply=None
    else:
        vc,ve=(14.54,7.72),(12.255,6.03)
        ground=[span(top,g1,g2)]
        supply=[span(top,v1,vc,[vc]),span(bottom,vc,ve,[vc,ve]),span(top,ve,v2,[ve])]
    return dict(board_sha256=proof['input_sha256'],power_pad_center_distance_mm=math.dist(v1,v2),
                ground_pad_center_distance_mm=math.dist(g1,g2),supply_plotted_segments_mm=supply,
                ground_plotted_segments_mm=ground,supply_planar_length_mm=sum(supply) if supply else None,
                ground_planar_length_mm=sum(ground),supply_full_stack_transitions=0 if previous else 2,
                ground_top_to_inner1_transitions=2 if previous else 0,
                bypass_loop_connected=bool(supply),method="Pad and barrel centerline witnesses on drilled Gerber polygons. Vertical travel excluded from planar sums. Plane path is one demonstrated path, not a current or inductance measurement.")


if __name__ == '__main__':
    args=argparse.ArgumentParser(description=__doc__)
    for key in ('board','plots','report'):
        args.add_argument(key,type=Path)
    args.add_argument('--previous',action='store_true',help='Read the earlier board with isolated C_ESD.pin1')
    args=args.parse_args()
    result=measure(args.board,args.plots,args.previous)
    args.report.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))
