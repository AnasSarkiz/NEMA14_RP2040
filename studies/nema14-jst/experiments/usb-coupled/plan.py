"""Copper-aware, bounded co-placement of support circuits around the proven MCU group.
Fixed copper, pad-origin transforms, original holes and electrical gates are retained.
Finite domains are diagnostic; infeasibility is not a global board proof.
"""
from pathlib import Path
import sys,json,math,time,copy,importlib.util,os
import numpy as np,shapely
from shapely.geometry import Point,Polygon,LineString,box
from shapely import affinity
from shapely.ops import unary_union
from ortools.sat.python import cp_model
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-18';sys.path.insert(0,str(R/'experiments/usb-zones'));from geometry import courts,tr,pin,contract,group,protected
sys.path.insert(0,str(R/'scripts'));from routing_geometry import resolve_copper_nets
s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pad=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pad({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
j=resolve_copper_nets(json.load(open(R/'artifacts/iteration-17/candidate.circuit.json')));start=json.load(open(R/'experiments/usb-zones/corrected-poses.json'));src={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};sp={e['source_port_id']:e for e in j if e['type']=='source_port'};pp={e['pcb_port_id']:e for e in j if e['type']=='pcb_port'}
# These three local parts may rotate/move but all19 internal MCU targets remain hard.
fixed_names=(set(group)-{'C_IO49','C_IO10','C_XOUT'})|(protected-{'C_VCP'})|{'J_PD','J_DATA','BZ1'};fp={n:start[n] for n in fixed_names};cluster='--cluster' in sys.argv or '--buzzer-only' in sys.argv
remaining=sorted(set(courts)-fixed_names)
if cluster:remaining=[n for n in remaining if n in {'C_REF','Q_BUZZER','D_BUZZER','C_BUZZER','R_BUZZER_GATE','R_BUZZER_PD','U_BUCK','C_BUCK_IN','C_BOOTSTRAP','L_BUCK','C_BUCK_OUT1','C_BUCK_OUT2','C_IO49','C_IO10','C_XOUT','C_VCP'}]
if '--buzzer-only' in sys.argv:
 remaining=[n for n in remaining if n in {'C_REF','Q_BUZZER','D_BUZZER','C_BUZZER','R_BUZZER_GATE','R_BUZZER_PD','C_IO49'}]
 for n in ['C_IO10','C_XOUT']:fp[n]=start[n]
fg={n:tr(courts[n],n,p) for n,p in fp.items()};T=time.monotonic()
records=[];holes=[];own={}
for e in j:
 if e['type']=='pcb_smtpad':
  port=sp[pp[e['pcb_port_id']]['source_port_id']];n=src[port['source_component_id']];own.setdefault(n,[]).append((cu.pad_shape(e),port.get('subcircuit_connectivity_map_key')))
 elif e['type']=='pcb_via':
  records.append((cu.pad_shape(e),e['layers'],e['subcircuit_connectivity_map_key']));holes.append(cu.pad_shape(e,True))
 elif e['type']=='pcb_trace':
  for a,b in zip(e['route'],e['route'][1:]):
   if a['layer']==b['layer']:records.append((LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(max(a['width'],b['width'])/2,quad_segs=16),[a['layer']],e['subcircuit_connectivity_map_key']))
axis=np.arange(-17.4,17.40001,.2 if cluster else .1);xx,yy=np.meshgrid(axis,axis);X=xx.ravel();Y=yy.ravel();domains={};contract_keys=lambda c:tuple(c[k] for k in ['a','pa','b','pb']);prior=json.load(open(R/'artifacts/iteration-17/native-pad-locality.json'));hardkeys={contract_keys(c) for c in prior if c['pass']};old=json.load(open(R/'artifacts/iteration-17/validation.json'))
if '--current-only' not in sys.argv:hardkeys|={contract_keys(c) for c in old['regressions_from_routed_control']}
if '--all-targets' in sys.argv:hardkeys={contract_keys(c) for c in contract}
for c in contract:
 if c['a'] in group and c['b'] in group:hardkeys.add(contract_keys(c))
def hintpin(n,label,p):
 hits=[(z['name'],z) for z in sp.values() if src.get(z['source_component_id'])==n and (z['name']==label or label in z.get('port_hints',[]))];assert len(hits)==1,(n,label);return pin(n,hits[0][0],p)
# AABB Minkowski is conservative for rounded pads, actual fixed trace/via boundary is retained.
def forbidden(g,localpad,clearance):
 b=localpad.bounds;expanded=g.buffer(clearance,quad_segs=16);return unary_union([affinity.translate(expanded,-x,-y) for x,y in [(b[0],b[1]),(b[0],b[3]),(b[2],b[1]),(b[2],b[3])]]).convex_hull
for n in remaining:
 rows=[]
 for rot in [0,90,180,270]:
  b=tr(courts[n],n,[0,0,rot]).bounds;bb=np.stack([X+b[0],Y+b[1],X+b[2],Y+b[3]],axis=1);ok=(bb[:,0]>=-17.49)&(bb[:,1]>=-17.49)&(bb[:,2]<=17.49)&(bb[:,3]<=17.49)
  for f in fg.values():
   z=f.bounds;ok&=(bb[:,2]<=z[0]-.005)|(bb[:,0]>=z[2]+.005)|(bb[:,3]<=z[1]-.005)|(bb[:,1]>=z[3]+.005)
  for hx in [-13,13]:
   for hy in [-13,13]:
    dx=np.maximum(np.maximum(bb[:,0]-hx,hx-bb[:,2]),0);dy=np.maximum(np.maximum(bb[:,1]-hy,hy-bb[:,3]),0);ok&=dx*dx+dy*dy>=3.205**2
  cost=.08*(abs(X-start[n][0])+abs(Y-start[n][1]))
  for c in contract:
   if c['a']==n:label,other,op=c['pa'],c['b'],c['pb']
   elif c['b']==n:label,other,op=c['pb'],c['a'],c['pa']
   else:continue
   px,py=pin(n,label,[0,0,rot]);ox,oy=pin(other,op,fp.get(other,start[other]));d=abs(X+px-ox)+abs(Y+py-oy);cost+=c.get('weight',1)*.03*d
   if other in fp and contract_keys(c) in hardkeys:ok&=d<=c['limit']-.003
  if n=='C_REF':
   p=pin(n,'pin1',[0,0,rot]);q=pin('U_DRV','REF',start['U_DRV']);cost+=.6*(abs(X+p[0]-q[0])+abs(Y+p[1]-q[1]))
  # Remove positions that cannot clear actual fixed traces/vias at their actual SMT pads.
  ids=np.where(ok)[0]
  if not len(ids):continue
  points=shapely.points(X[ids],Y[ids]);valid=np.ones(len(ids),dtype=bool)
  for g,net in own[n]:
   local=affinity.translate(affinity.rotate(g,rot-start[n][2],origin=tuple(start[n][:2])),-start[n][0],-start[n][1]);pbox=local.bounds;valid&=(X[ids]+pbox[0]>=-17.25)&(Y[ids]+pbox[1]>=-17.25)&(X[ids]+pbox[2]<=17.25)&(Y[ids]+pbox[3]<=17.25)
   blockers=[forbidden(h,local,.155) for h,ls,key in records if 'top' in ls and net!=key];blockers += [forbidden(h,local,.120) for h in holes]
   union=unary_union(blockers);valid &= ~shapely.intersects(union,points)
  if n=='C_IADC_A':
   px,py=pin(n,'pin1',[0,0,rot]);ox,oy=pin('U_IA','OUT',start['U_IA']);span=sum(abs(a-b) for a,b in zip(pin('R_IA','pin1',[0,0,0]),pin('R_IA','pin2',[0,0,0])));valid &= abs(X[ids]+px-ox)+abs(Y[ids]+py-oy)<=12+2+span
  for i in ids[np.where(valid)[0]]:rows.append({'pose':[round(float(X[i]),6),round(float(Y[i]),6),rot],'box':bb[i].tolist(),'cost':float(cost[i])})
 rows.sort(key=lambda q:q['cost']);seen={};kept=[]
 for q in rows:
  p=q['pose'];key=(math.floor(p[0]),math.floor(p[1]),p[2]);count=seen.get(key,0)
  if cluster or count<8:kept.append(q);seen[key]=count+1
  if not cluster and len(kept)>=2400:break
 domains[n]=kept;print(n,len(rows),'legal',len(kept),'retained',flush=True)
 if not kept:
  (A/'domain-empty.json').write_text(json.dumps({'part':n,'grid_mm':.1,'fixed':sorted(fp),'hard_targets':[c for c in contract if contract_keys(c) in hardkeys],'not_global_impossibility':True},indent=2)+'\n');raise RuntimeError('No legal domain '+n)
(A/('cluster-domains.json' if cluster else 'domains.json')).write_text(json.dumps({n:{'choices':len(v),'best':v[0]} for n,v in domains.items()},indent=2)+'\n')
m=cp_model.CpModel();v={};bs={};ix=[];iy=[];pv={};costs=[]
for n,rows in domains.items():
 choice=m.new_int_var(0,len(rows)-1,n);v[n]=choice;b=[m.new_int_var(-22000,22000,n+'b'+str(k)) for k in range(4)];bs[n]=b;cost=m.new_int_var(0,10000000,n+'cost');m.add_allowed_assignments([choice,*b,cost],[[i,math.floor(q['box'][0]*1000)-2,math.floor(q['box'][1]*1000)-2,math.ceil(q['box'][2]*1000)+2,math.ceil(q['box'][3]*1000)+2,round(q['cost']*100)] for i,q in enumerate(rows)]);costs.append(cost);w=m.new_int_var(1,12000,'w');h=m.new_int_var(1,12000,'h');m.add(w==b[2]-b[0]);m.add(h==b[3]-b[1]);ix.append(m.new_interval_var(b[0],w,b[2],n+'ix'));iy.append(m.new_interval_var(b[1],h,b[3],n+'iy'))
m.add_no_overlap_2d(ix,iy)
def ppv(n,label):
 if n in fp:return [round(q*1000) for q in hintpin(n,label,fp[n])]
 if (n,label) not in pv:
  points=[hintpin(n,label,row['pose']) for row in domains[n]];vs=[m.new_int_var(-24000,24000,n+label+str(k)) for k in range(2)]
  for k in range(2):m.add_element(v[n],[round(q[k]*1000) for q in points],vs[k])
  pv[n,label]=vs
 return pv[n,label]
def distance(a,b):
 p,q=ppv(*a),ppv(*b);out=[]
 for k in range(2):
  signed=m.new_int_var(-50000,50000,'signed_distance');m.add(signed==p[k]-q[k]);d=m.new_int_var(0,50000,'distance');m.add_abs_equality(d,signed);out.append(d)
 return sum(out)
active_targets=[]
for c in contract:
 if c['a'] not in fp and c['a'] not in remaining or c['b'] not in fp and c['b'] not in remaining:continue
 d=distance((c['a'],c['pa']),(c['b'],c['pb']))
 if contract_keys(c) in hardkeys:m.add(d<=round(c['limit']*1000)-3);active_targets.append(c)
 else:
  excess=m.new_int_var(0,100000,'unmet');m.add(excess>=d-round(c['limit']*1000));costs.append(excess*100)
fly=[(('BZ1','_NEG'),('D_BUZZER','anode')),(('D_BUZZER','cathode'),('BZ1','_POS'))];switch=[(('C_BUZZER','pin1'),('BZ1','_POS')),(('BZ1','_NEG'),('Q_BUZZER','D')),(('Q_BUZZER','S'),('C_BUZZER','pin2'))]
m.add(sum(distance(a,b) for a,b in fly)<=13324);m.add(sum(distance(a,b) for a,b in switch)<=35399)
m.add(distance(('R_BUZZER_GATE','pin2'),('Q_BUZZER','G'))<=5000);m.add(distance(('R_BUZZER_PD','pin1'),('Q_BUZZER','G'))<=5000)
m.minimize(sum(costs));solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=180;solver.parameters.num_search_workers=8
class Save(cp_model.CpSolverSolutionCallback):
 def on_solution_callback(self):
  poses={**fp,**{n:domains[n][self.value(z)]['pose'] for n,z in v.items()}};(R/('experiments/usb-coupled/buzzer-poses.json' if '--buzzer-only' in sys.argv else 'experiments/usb-coupled/cluster-poses.json' if cluster else 'experiments/usb-coupled/poses.json')).write_text(json.dumps(poses,indent=2)+'\n');print('FEASIBLE',self.objective_value,flush=True)
  if cluster:self.stop_search()
s=solver.solve(m,Save());report={'status':solver.status_name(s),'domain_generation_and_solve_seconds':time.monotonic()-T,'solver_budget_seconds':180,'grid_mm':.2 if cluster else .1,'max_retained_choices':None if cluster else 2400,'movable_parts':remaining,'fixed_parts':sorted(fp),'hard_locality_targets':len(active_targets),'active_hard_targets':active_targets,'flyback_L1_budget_mm':13.324,'switch_L1_budget_mm':35.399,'engineering_rules_unchanged':True,'not_global_infeasibility_proof':True,'cluster_coupon_only':cluster,'other_components_unplaced_in_coupon':cluster,'no_native_routing_attempted':True};(A/('buzzer-placement.json' if '--buzzer-only' in sys.argv else 'cluster-placement.json' if cluster else 'placement.json')).write_text(json.dumps(report,indent=2)+'\n');print(report,flush=True)
