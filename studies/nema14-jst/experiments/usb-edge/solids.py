"""Supplier STEP-body and assumed cable-envelope screen. Not enclosure or physical fit."""
from pathlib import Path
import json,hashlib,math,gzip
import cadquery as cq
ROOT=Path(__file__).resolve().parents[2];A=ROOT/'artifacts/iteration-15'
def raw_bytes(p):return p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes())
def read(p):return json.loads(raw_bytes(p))
plug=read(A/'jst-plug.json');assert plug['board_sha256']==hashlib.sha256(raw_bytes(A/'datum.circuit.json')).hexdigest(),'JST envelope does not match exact archived board'
catalog=read(ROOT/'src/jlcpcb-catalog.json');cache={};fallback={};hashes={};objcache={}
def cadpoint(q,e):
 q=[q[k]-e['model_origin_position'][a] for k,a in enumerate('xyz')]
 for a in 'xyz':
  t=math.radians(e['rotation'][a]);c,s=math.cos(t),math.sin(t);x,y,z=q
  q=[x,c*y-s*z,s*y+c*z] if a=='x' else [c*x+s*z,y,-s*x+c*z] if a=='y' else [c*x-s*y,s*x+c*y,z]
 return [q[k]+e['position'][a] for k,a in enumerate('xyz')]
def bb(s):
 b=s.BoundingBox();return [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
def block(b):return cq.Workplane('XY').box(*(b[k+3]-b[k] for k in range(3))).val().translate(tuple((b[k]+b[k+3])/2 for k in range(3)))
def overlap(a,b):return all(a[k+3]>b[k]+1e-7 and b[k+3]>a[k]+1e-7 for k in range(3))
def gap(a,b):return math.sqrt(sum(max(a[k]-b[k+3],b[k]-a[k+3],0)**2 for k in range(3)))
def shapes(j):
 sc={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};pcs={e['source_component_id']:e for e in j if e['type']=='pcb_component'};out={};broad={}
 for e in j:
  if e['type']!='cad_component' or not e.get('model_obj_url') or pcs[e['source_component_id']].get('do_not_place'):continue
  n=sc[e['source_component_id']];part=catalog['parts']['C165948' if n in ['J_PD','J_DATA'] else catalog['components'][n]];op=ROOT/next(p for p in part['modelFiles'] if p.endswith('.obj'));assert hashlib.sha256(op.read_bytes()).hexdigest()==part['sha256']['obj']
  if str(op) not in objcache:objcache[str(op)]=[list(map(float,l.split()[1:4])) for l in op.read_text().splitlines() if l.startswith('v ')]
  vv=[cadpoint(v,e) for v in objcache[str(op)]];broad[n]=[min(v[k] for v in vv) for k in range(3)]+[max(v[k] for v in vv) for k in range(3)]
 for e in j:
  if e['type']!='cad_component' or not e.get('model_step_url') or pcs[e['source_component_id']].get('do_not_place'):continue
  n=sc[e['source_component_id']];
  if n not in ['J_PD','J_DATA'] and not any(overlap(broad[n],broad[u]) for u in ['J_PD','J_DATA']):
   out[n]=block(broad[n]);continue
  part=catalog['parts']['C165948' if n in ['J_PD','J_DATA'] else catalog['components'][n]];rel=next(p for p in part['modelFiles'] if p.endswith('.step'));p=ROOT/rel;assert hashlib.sha256(p.read_bytes()).hexdigest()==part['sha256']['step'];hashes[rel]=part['sha256']['step']
  if rel not in cache:
   try:
    print('STEP',rel,flush=True);shape=cq.importers.importStep(str(p)).val()
    if not shape.isValid():raise ValueError('invalid STEP')
   except Exception as exc:
    op=ROOT/next(p for p in part['modelFiles'] if p.endswith('.obj'));assert hashlib.sha256(op.read_bytes()).hexdigest()==part['sha256']['obj'];points=[list(map(float,l.split()[1:4])) for l in op.read_text().splitlines() if l.startswith('v ')];shape=block([min(q[k] for q in points) for k in range(3)]+[max(q[k] for q in points) for k in range(3)]);fallback[rel]=str(exc)
   cache[rel]=shape
  s=cache[rel].copy().translate(tuple(-e['model_origin_position'][k] for k in 'xyz'))
  for a,v in [('x',(1,0,0)),('y',(0,1,0)),('z',(0,0,1))]:
   if e['rotation'][a]:s=s.rotate((0,0,0),v,e['rotation'][a])
  out[n]=s.translate(tuple(e['position'][k] for k in 'xyz'))
 return out
out={'scope':__doc__,'assumptions':['USB overmold screen only: 10 mm wide, 7 mm tall, 30 mm outward from the mating face, centered 1.6 mm above the board surface. No selected USB cable CAD was available. Intended metal insertion into its own socket is excluded.','JST catalog housing/withdrawal/grip use src/side-entry-plug.ts assumptions, not an actual cable solid.','All four 3.2 mm radius screw reserves are projected through the full body height; no smaller screw or tool has been substituted.','No NEMA14 enclosure CAD was available; wall aperture, recess, insertion force, rear magnet/motor and real handling remain unverified.'],'cases':{}}
for mode in ['flush','outward049','datum']:
 print('mode',mode,flush=True)
 j=read(A/(mode+'.circuit.json'));ss=shapes(j);rows={'board_sha256':hashlib.sha256(raw_bytes(A/(mode+'.circuit.json'))).hexdigest(),'supplier_body_count':len(ss),'broadphase':'SHA-verified transformed OBJ vertices first; STEP only for USB and overlapping supplier bounds. Disjoint bounds cannot intersect. All USB screw/envelope distances use STEP.','USB':{},'screw_intersections':[]}
 for n in ['J_PD','J_DATA']:
  s=ss[n];b=bb(s);hits=[]
  for other,t in ss.items():
   if other==n or not overlap(b,bb(t)):continue
   v=s.intersect(t).Volume()
   if v>1e-6:hits.append({'part':other,'volume_mm3':v,'geometry':'STEP or documented OBJ fallback'})
  reserves=[]
  for x in [-13,13]:
   for y in [-13,13]:
    cylinder=cq.Workplane('XY').circle(3.2).extrude(100).val().translate((x,y,-50));distance=s.distance(cylinder);v=s.intersect(cylinder).Volume() if overlap(b,bb(cylinder)) else 0;reserves.append({'center':[x,y],'distance_mm':distance,'intersection_volume_mm3':v})
    if v>1e-6:rows['screw_intersections'].append({'part':n,'center':[x,y],'volume_mm3':v})
  r={'bounds':b,'other_fitted_body_intersections':hits,'screw_reserves':reserves}
  if mode!='baseline':
   sign=1 if n=='J_PD' else -1;face=b[4] if sign==1 else b[1];x=(b[0]+b[3])/2;eb=[x-5,face if sign==1 else face-30,-1.1,x+5,face+30 if sign==1 else face,5.9];envelope=block(eb);collisions=[]
   for other,t in ss.items():
    if other==n or not overlap(eb,bb(t)):continue
    v=envelope.intersect(t).Volume()
    if v>1e-6:collisions.append({'part':other,'volume_mm3':v})
   r['assumed_USB_overmold_screen']={'bounds':eb,'intersections':collisions,'screw_reserve_min_clearance_mm':min(envelope.distance(cq.Workplane('XY').circle(3.2).extrude(100).val().translate((a,z,-50))) for a in [-13,13] for z in [-13,13]),'physical_fit_verified':False}
  rows['USB'][n]=r
 if mode=='datum':
  rows['USB_vs_JST_envelopes']={}
  for label in ['seated_envelope','withdrawal_sweep','service_grip_envelope']:
   q=plug[label];shape=block(q['min']+q['max']);rows['USB_vs_JST_envelopes'][label]=[{ 'USB':n,'distance_mm':s.distance(shape),'intersection_volume_mm3':s.intersect(shape).Volume() if overlap(bb(s),bb(shape)) else 0} for n,s in ss.items() if n in ['J_PD','J_DATA']]
 out['cases'][mode]=rows
out['supplier_STEP_sha256']=hashes;out['unreadable_STEP_using_conservative_OBJ_bounds']=fallback;out['physical_fit_verified']=False
(A/'solids.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({m:{n:{'body_hits':x['other_fitted_body_intersections'],'min_screw_gap':min(y['distance_mm'] for y in x['screw_reserves']),'assumed_plug':x.get('assumed_USB_overmold_screen')} for n,x in q['USB'].items()} for m,q in out['cases'].items()},indent=2))
