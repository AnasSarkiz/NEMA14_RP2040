"""Bounded placement search. Final native geometry and actual copper must be checked separately."""
from pathlib import Path
import json,gzip,math,time,sys
import numpy as np
import importlib.util
sys.path.insert(0,str(R) if 'R' in globals() else str(Path(__file__).resolve().parents[2]))
from shapely.geometry import Polygon,Point
from shapely import affinity
from ortools.sat.python import cp_model
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-16';A.mkdir(exist_ok=True)
j=json.loads(gzip.decompress((R/'artifacts/iteration-15/datum.circuit.json.gz').read_bytes()));sc={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};pc={e['pcb_component_id']:sc.get(e['source_component_id']) for e in j if e['type']=='pcb_component'};co={sc[e['source_component_id']]:e for e in j if e['type']=='pcb_component'};sp={e['source_port_id']:e for e in j if e['type']=='source_port'}
poses={n:[p['display_offset_x'],p['display_offset_y'],p['rotation']] for n,p in co.items()};courts={pc[e['pcb_component_id']]:Polygon([(v['x'],v['y']) for v in e['outline']]) for e in j if e['type']=='pcb_courtyard_outline' and e['layer']=='top'};ports={(sc[sp[e['source_port_id']]['source_component_id']],sp[e['source_port_id']]['name']):(e['x'],e['y']) for e in j if e['type']=='pcb_port'}
def tr(g,n,p):
 old=poses[n];g=affinity.rotate(g,p[2]-old[2],origin=(old[0],old[1]));return affinity.translate(g,p[0]-old[0],p[1]-old[1])
def pin(n,pn,p):
 q=tr(Point(*ports[n,pn]),n,p);return [q.x,q.y]
# Mechanical nodes and established driver/shunt/Kelvin/charge-pump geometry are held as controls.
fixed_names={'J_PD','J_DATA','J_MOTOR','U_ENCODER','U_DRV','R_SA','R_SB','R_SHUNT_A','R_SHUNT_B','U_IA','U_IB','C_IA','C_IB','C_VM','C_CP','C_VCP','C_VREG'}
fixedposes={n:poses[n] for n in fixed_names};fixedposes['J_PD']=[4.55,12.6155672,180];fixedposes['J_DATA']=[-4.55,-12.6155672,0]
for name,p in fixedposes.items():
 if name not in ['J_PD','J_DATA','J_MOTOR','U_ENCODER']:fixedposes[name]=[p[0]-5.3,p[1]-3,p[2]]
fixed={n:tr(courts[n],n,p) for n,p in fixedposes.items() if n in courts}
for i,(n,g) in enumerate(fixed.items()):
 for k,h in list(fixed.items())[i+1:]:
  if g.intersection(h).area>1e-7:raise RuntimeError('Fixed controls overlap '+n+' '+k+' '+str(g.bounds)+' '+str(h.bounds)+' area='+str(g.intersection(h).area))
movable=sorted(set(courts)-set(fixed));contract=json.loads((R/'scripts/locality-contract.json').read_text());previous={}
for q in contract:
 p,z=ports[q['a'],q['pa']],ports[q['b'],q['pb']];previous[tuple(q[k] for k in ['a','pa','b','pb'])]=abs(p[0]-z[0])+abs(p[1]-z[1])<=q['limit']+1e-6
xs=np.arange(-17.2,17.20001,.2);xx,yy=np.meshgrid(xs,xs);x,y=xx.ravel(),yy.ravel();domains={};t0=time.monotonic();maximum=1200
for n in movable:
 rows=[]
 for rot in [poses[n][2],(poses[n][2]+90)%360,(poses[n][2]+180)%360,(poses[n][2]+270)%360]:
  z=tr(courts[n],n,[0,0,rot]).bounds;bb=np.stack([x+z[0],y+z[1],x+z[2],y+z[3]],axis=1);ok=(bb[:,0]>=-17.45)&(bb[:,1]>=-17.45)&(bb[:,2]<=17.45)&(bb[:,3]<=17.45)
  for h in fixed.values():
   b=h.bounds;ok &= (bb[:,2]<=b[0]-.015)|(bb[:,0]>=b[2]+.015)|(bb[:,3]<=b[1]-.015)|(bb[:,1]>=b[3]+.015)
  for hx in [-13,13]:
   for hy in [-13,13]:
    dx=np.maximum(np.maximum(bb[:,0]-hx,hx-bb[:,2]),0);dy=np.maximum(np.maximum(bb[:,1]-hy,hy-bb[:,3]),0);ok &= dx*dx+dy*dy>=3.205**2
  # Fixed endpoints enforce every previously passing electrical target, without changing any limit.
  score=.15*(abs(x-poses[n][0])+abs(y-poses[n][1]));score+=.05*((rot-poses[n][2])%360!=0)
  for c in contract:
   if c['a']==n:pn,other,op=c['pa'],c['b'],c['pb']
   elif c['b']==n:pn,other,op=c['pb'],c['a'],c['pa']
   else:continue
   px,py=pin(n,pn,[0,0,rot]);tp=fixedposes.get(other,poses[other]);ox,oy=pin(other,op,tp);d=abs(x+px-ox)+abs(y+py-oy);score+=float(c.get('weight',1))*.1*d
   if other in fixedposes and previous[tuple(c[k] for k in ['a','pa','b','pb'])]:ok &= d<=c['limit']-.005
  inds=np.where(ok)[0]
  for i in inds:rows.append({'pose':[round(float(x[i]),6),round(float(y[i]),6),rot],'box':[float(v) for v in bb[i]],'cost':float(score[i])})
 rows.sort(key=lambda q:q['cost']);seen={};diverse=[]
 for q in rows:
  p=q['pose'];key=(math.floor(p[0]),math.floor(p[1]),p[2]);count=seen.get(key,0)
  if count<6:diverse.append(q);seen[key]=count+1
  if len(diverse)>=maximum:break
 if not diverse:raise RuntimeError('No legal domain '+n)
 domains[n]=diverse;print(n,len(diverse),flush=True)
(A/'domains-summary.json').write_text(json.dumps({n:{'choices':len(v),'best':v[0]} for n,v in domains.items()},indent=2)+'\n')
m=cp_model.CpModel();choice={};intervalx=[];intervaly=[];costs=[];pinvars={}
for n,rows in domains.items():
 v=m.new_int_var(0,len(rows)-1,n);choice[n]=v;q=[m.new_int_var(-18000,18000,n+str(k)) for k in range(4)];cost=m.new_int_var(0,2000000,n+'cost');m.add_allowed_assignments([v,*q,cost],[[i,math.floor(z['box'][0]*1000)-7,math.floor(z['box'][1]*1000)-7,math.ceil(z['box'][2]*1000)+7,math.ceil(z['box'][3]*1000)+7,round(z['cost']*100)] for i,z in enumerate(rows)]);w=m.new_int_var(1,14000,n+'w');h=m.new_int_var(1,14000,n+'h');m.add(w==q[2]-q[0]);m.add(h==q[3]-q[1]);intervalx.append(m.new_interval_var(q[0],w,q[2],n+'ix'));intervaly.append(m.new_interval_var(q[1],h,q[3],n+'iy'));costs.append(cost)
m.add_no_overlap_2d(intervalx,intervaly)
def pvar(n,pn):
 key=(n,pn)
 if key in pinvars:return pinvars[key]
 if n not in choice:return [round(v*1000) for v in pin(n,pn,fixedposes[n])]
 values=[pin(n,pn,v['pose']) for v in domains[n]];vs=[]
 for k in range(2):
  v=m.new_int_var(-22000,22000,n+pn+str(k));m.add_element(choice[n],[round(q[k]*1000) for q in values],v);vs.append(v)
 pinvars[key]=vs;return vs
retained=[]
for c in ([] if '--physical-only' in sys.argv else contract):
 if not previous[tuple(c[k] for k in ['a','pa','b','pb'])] or not(c['a'] in choice or c['b'] in choice):continue
 p,z=pvar(c['a'],c['pa']),pvar(c['b'],c['pb']);ds=[]
 for k in range(2):
  d=m.new_int_var(-50000,50000,'d');ad=m.new_int_var(0,50000,'a');m.add(d==p[k]-z[k]);m.add_abs_equality(ad,d);ds.append(ad)
 m.add(sum(ds)<=round(c['limit']*1000)-3);retained.append(c)
m.minimize(sum(costs));solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=90;solver.parameters.num_search_workers=8
class Save(cp_model.CpSolverSolutionCallback):
 def on_solution_callback(self):
  result={**fixedposes,**{n:domains[n][self.value(v)]['pose'] for n,v in choice.items()}};(R/'experiments/usb-clean/poses.json').write_text(json.dumps(result,indent=2)+'\n');print('FEASIBLE',self.objective_value,flush=True)
status=solver.solve(m,Save());r={'status':solver.status_name(status),'seconds':time.monotonic()-t0,'solver_budget_seconds':90,'grid_mm':.2,'movable':movable,'fixed':fixedposes,'retained_previously_passed_locality':retained,'native_routing_attempted':False,'physical_only_comparison':('--physical-only' in sys.argv),'locality_gate_not_waived':True,'no_solution_is_not_impossibility_proof':True};(A/'packing.json').write_text(json.dumps(r,indent=2)+'\n');print(r['status'],flush=True)
