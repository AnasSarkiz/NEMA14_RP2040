"""Specific copper-first correction after measured two-shorts/edge diagnostic.
Uses actual native pads/traces and exact old/new source-origin transforms.
"""
from geometry import *
import numpy as np,importlib.util,sys,gzip
from shapely.geometry import LineString,box
sys.path.insert(0,str(R/'scripts'));s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pad=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pad({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
j=json.loads(gzip.decompress((A/'physical-control-candidate.circuit.json.gz').read_bytes()));sc={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};sp={e['source_port_id']:e for e in j if e['type']=='source_port'};pp={e['pcb_port_id']:e for e in j if e['type']=='pcb_port'};initial=json.load(open(R/'experiments/usb-zones/physical-poses.json'));p={n:list(q) for n,q in initial.items()};p['C_BULK'][1]-=.08;p['C_REF']=[10.31,-1.45,90];p['R_CC2'][1]=2.752;p['R_STATUS_R'][1]=4.703;p['TP_SWCLK']=[16.1,1.07,0]
raw=[]
for e in j:
 if e['type'] in ['pcb_smtpad','pcb_plated_hole','pcb_via']:
  source=sp.get(pp.get(e.get('pcb_port_id'),{}).get('source_port_id'),{});raw.append((sc.get(source.get('source_component_id')),cu.pad_shape(e),e.get('layers',[e.get('layer','top')])))
 elif e['type']=='pcb_trace':
  for a,b in zip(e['route'],e['route'][1:]):
   if a['route_type']==b['route_type']=='wire' and a['layer']==b['layer']:raw.append((None,LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(a['width']/2),[a['layer']]))
def transformed(g,n,q):
 z=initial[n];return affinity.translate(affinity.rotate(g,q[2]-z[2],origin=tuple(z[:2])),q[0]-z[0],q[1]-z[1])
def find(n):
 axis=np.arange(-17,17.00001,.05);xx,yy=np.meshgrid(axis,axis);xs=xx.ravel();ys=yy.ravel();candidates=[]
 for rot in [0,90,180,270]:
  b=tr(courts[n],n,[0,0,rot]).bounds;bb=np.stack([xs+b[0],ys+b[1],xs+b[2],ys+b[3]],axis=1);ok=(bb[:,0]>=-17.45)&(bb[:,1]>=-17.45)&(bb[:,2]<=17.45)&(bb[:,3]<=17.45)
  for k,q in p.items():
   if k==n:continue
   z=tr(courts[k],k,q).bounds;ok&=(bb[:,2]<=z[0]-.002)|(bb[:,0]>=z[2]+.002)|(bb[:,3]<=z[1]-.002)|(bb[:,1]>=z[3]+.002)
  for hx in [-13,13]:
   for hy in [-13,13]:
    dx=np.maximum(np.maximum(bb[:,0]-hx,hx-bb[:,2]),0);dy=np.maximum(np.maximum(bb[:,1]-hy,hy-bb[:,3]),0);ok&=dx*dx+dy*dy>=3.205**2
  for i in np.where(ok)[0]:candidates.append([abs(xs[i]-initial[n][0])+abs(ys[i]-initial[n][1]),[round(float(xs[i]),6),round(float(ys[i]),6),rot]])
 candidates.sort();ob=[(owner,transformed(g,owner,p[owner]) if owner in p else g,ls) for owner,g,ls in raw if owner!=n];own=[(g,ls) for owner,g,ls in raw if owner==n];safe=box(-17.25,-17.25,17.25,17.25)
 for score,q in candidates:
  good=True
  for g,ls in own:
   g=transformed(g,n,q)
   if not safe.covers(g):good=False;break
   if any(set(ls)&set(ols) and g.distance(h)<.152 for owner,h,ols in ob):good=False;break
  if good:return q
 raise RuntimeError('No local legal zone '+n)
p['TP_SWDIO']=find('TP_SWDIO')
# Final court check includes all nominally fixed controls, exact circles, and board.
pairs=[]
for i,(n,q) in enumerate(p.items()):
 g=tr(courts[n],n,q)
 for k,z in list(p.items())[i+1:]:
  area=g.intersection(tr(courts[k],k,z)).area
  if area>1e-7:pairs.append([n,k,area])
assert not pairs,pairs
(R/'experiments/usb-zones/corrected-poses.json').write_text(json.dumps(p,indent=2)+'\n');changes=[{'part':n,'before':initial[n],'after':q} for n,q in p.items() if q!=initial[n]];(A/'local-corrections.json').write_text(json.dumps(changes,indent=2)+'\n');print(changes)
