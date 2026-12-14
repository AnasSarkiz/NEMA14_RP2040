import sys,copy,json; sys.path.insert(0,'/home/claude/scripts')
from copper import *
def shift_el(e,dx,dy):
  for k in ('x','y'):
    pass
  if 'x' in e and isinstance(e['x'],(int,float)): e['x']+=dx; e['y']+=dy
  for k in ('center','anchor_position','position'):
    if isinstance(e.get(k),dict) and 'x' in e[k]: e[k]['x']+=dx; e[k]['y']+=dy
  for k in ('points','route','outline'):
    if isinstance(e.get(k),list):
      for p in e[k]:
        if isinstance(p,dict) and 'x' in p: p['x']+=dx; p['y']+=dy
  if e['type']=='cad_component' and isinstance(e.get('position'),dict): pass
def apply_moves(d,moves):
  d=copy.deepcopy(d); src,pc,cid,sp,pp,net=maps(d)
  ids={cid[n]:v for n,v in moves.items()}
  for e in d:
    pid=e.get('pcb_component_id')
    if pid in ids and e['type']!='pcb_trace':
      dx,dy=ids[pid]; shift_el(e,dx,dy)
  return d
def courtyards(d):
  src,pc,cid,sp,pp,net=maps(d); out={}
  for e in d:
    if e['type']=='pcb_courtyard_outline':
      pts=e.get('outline') or e.get('points'); xs=[p['x'] for p in pts]; ys=[p['y'] for p in pts]
      n=pc[e['pcb_component_id']]; b=(min(xs),min(ys),max(xs),max(ys))
      o=out.get(n); out[n]=b if not o else (min(o[0],b[0]),min(o[1],b[1]),max(o[2],b[2]),max(o[3],b[3]))
  layer={pc[e['pcb_component_id']]:e.get('layer') for e in d if e['type']=='pcb_component'}
  return out,layer
def evaluate(d0,moves,clear=0.15,verbose=True):
  d=apply_moves(d0,moves); its,kn=items(d)
  moved={i['id'] for i in its if i['comp'] in moves}
  v=violations(its,clear=clear,only=moved)
  hard=[];rip=set()
  for dd,a,b in v:
    o=b if a['id'] in moved else a
    m=a if a['id'] in moved else b
    if o['kind'] in('seg','pcb_via') and o['comp'] is None: rip.add((o['kind'],o['id'] if o['kind']=='pcb_via' else o['id']))
    else: hard.append((dd,m['comp'],o['comp'] or o['kind'],kn.get(m['net'],m['net']),kn.get(o['net'],o['net'])))
  cy,lay=courtyards(d); cov=[]
  for a in moves:
    if a not in cy: continue
    for b,bb in cy.items():
      if b==a or lay.get(b)!=lay.get(a) or (b in moves and b<a): continue
      A=cy[a]
      if not(A[2]<=bb[0] or bb[2]<=A[0] or A[3]<=bb[1] or bb[3]<=A[1]): cov.append((a,b))
  if verbose:
    print('hard',len(hard)); [print('  ',h) for h in sorted(set(hard))]
    print('courtyard overlaps',cov); print('rip',len(rip))
  return d,hard,cov,rip
import math
def rot_pt(x,y,cx,cy,a):
  c,s=round(math.cos(a)),round(math.sin(a)); dx,dy=x-cx,y-cy
  return cx+dx*c-dy*s, cy+dx*s+dy*c
def place(d,name,nx,ny,rot90=0):
  """move comp center to (nx,ny), rotating by rot90*90deg ccw about its center first. in-place on d."""
  src,pc,cid,sp,pp,net=maps(d); pid=cid[name]
  comp=[e for e in d if e['type']=='pcb_component' and e['pcb_component_id']==pid][0]
  cx,cy=comp['center']['x'],comp['center']['y']; a=rot90*math.pi/2
  def tp(x,y):
    x,y=rot_pt(x,y,cx,cy,a); return x+nx-cx,y+ny-cy
  for e in d:
    if e.get('pcb_component_id')!=pid or e['type']=='pcb_trace': continue
    if 'x' in e and isinstance(e.get('x'),(int,float)) and 'y' in e: e['x'],e['y']=tp(e['x'],e['y'])
    for k in ('center','anchor_position','position'):
      if isinstance(e.get(k),dict) and 'x' in e[k]: e[k]['x'],e[k]['y']=tp(e[k]['x'],e[k]['y'])
    for k in ('points','route','outline'):
      if isinstance(e.get(k),list):
        for p in e[k]:
          if isinstance(p,dict) and 'x' in p: p['x'],p['y']=tp(p['x'],p['y'])
    if rot90%2==1:
      if e['type'] in('pcb_smtpad','pcb_solder_paste') and e.get('shape')=='rect': e['width'],e['height']=e['height'],e['width']
      if e['type']=='pcb_component': e['width'],e['height']=e['height'],e['width']
      if e['type']=='pcb_silkscreen_text': pass
    if e['type']=='pcb_component' and 'display_offset_x' in e: e['display_offset_x'],e['display_offset_y']=e['center']['x'],e['center']['y']
    if rot90 and e['type']=='pcb_component': e['rotation']=((e.get('rotation') or 0)+90*rot90)%360
    if rot90 and e['type']=='cad_component' and isinstance(e.get('rotation'),dict): e['rotation']['z']=((e['rotation'].get('z') or 0)+90*rot90)%360
  return d
