"""Seven-part local co-placement with1um translations; avoids a demonstrated coarse-grid miss.
This is an explicitly incomplete placement coupon, never full-board acceptance.
"""
from pathlib import Path
import sys,json,math,time,importlib.util
from ortools.sat.python import cp_model
from shapely.geometry import LineString
from shapely import affinity
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-18';sys.path.insert(0,str(R/'experiments/usb-zones'));from geometry import courts,tr,pin,contract,group,protected
sys.path.insert(0,str(R/'scripts'));from routing_geometry import resolve_copper_nets
s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pd=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pd({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
start=json.load(open(R/'experiments/usb-zones/corrected-poses.json'));j=resolve_copper_nets(json.load(open(R/'artifacts/iteration-17/candidate.circuit.json')));src={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};sp={e['source_port_id']:e for e in j if e['type']=='source_port'};pp={e['pcb_port_id']:e for e in j if e['type']=='pcb_port'}
mov=['C_REF','Q_BUZZER','D_BUZZER','C_BUZZER','R_BUZZER_GATE','R_BUZZER_PD','C_IO49'];fixed_names=(set(group)|protected|{'J_PD','J_DATA','BZ1'})-set(mov);fp={n:start[n] for n in fixed_names};m=cp_model.CpModel();vars={};bs={};ix=[];iy=[];pv={};t=time.monotonic();records=[];holes=[];own={}
for e in j:
 if e['type']=='pcb_smtpad':
  p=sp[pp[e['pcb_port_id']]['source_port_id']];n=src[p['source_component_id']];own.setdefault(n,[]).append((cu.pad_shape(e),p.get('subcircuit_connectivity_map_key')))
 elif e['type']=='pcb_via':records.append((cu.pad_shape(e).bounds,e['layers'],e['subcircuit_connectivity_map_key']));holes.append(cu.pad_shape(e,True).bounds)
 elif e['type']=='pcb_trace':
  for a,b in zip(e['route'],e['route'][1:]):
   if a['layer']==b['layer']:records.append((LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(a['width']/2).bounds,[a['layer']],e['subcircuit_connectivity_map_key']))
def offset_bounds(n,geoms,label,padmargin=0):
 x,y,r=vars[n];b=[m.new_int_var(-23000,23000,n+label+str(k)) for k in range(4)]
 for k in range(4):
  off=m.new_int_var(-6000,6000,n+label+'off');m.add_element(r,[(math.floor if k<2 else math.ceil)(g.bounds[k]*1000)+(-padmargin if k<2 else padmargin) for g in geoms],off);m.add(b[k]==(x if k%2==0 else y)+off)
 return b
def avoid(b,f,gap,label):
 opts=[m.new_bool_var(label+str(k)) for k in range(4)];m.add(b[2]<=math.floor((f[0]-gap)*1000)).only_enforce_if(opts[0]);m.add(b[0]>=math.ceil((f[2]+gap)*1000)).only_enforce_if(opts[1]);m.add(b[3]<=math.floor((f[1]-gap)*1000)).only_enforce_if(opts[2]);m.add(b[1]>=math.ceil((f[3]+gap)*1000)).only_enforce_if(opts[3]);m.add_bool_or(opts)
for n in mov:
 vars[n]=(m.new_int_var(-17400,17400,n+'x'),m.new_int_var(-17400,17400,n+'y'),m.new_int_var(0,3,n+'r'));b=offset_bounds(n,[tr(courts[n],n,[0,0,r]) for r in [0,90,180,270]],'court',2);bs[n]=b
 m.add(b[0]>=-17490);m.add(b[1]>=-17490);m.add(b[2]<=17490);m.add(b[3]<=17490);w=m.new_int_var(1,7000,n+'w');h=m.new_int_var(1,7000,n+'h');m.add(w==b[2]-b[0]);m.add(h==b[3]-b[1]);ix.append(m.new_interval_var(b[0],w,b[2],n+'ix'));iy.append(m.new_interval_var(b[1],h,b[3],n+'iy'))
 for other,p in fp.items():avoid(b,tr(courts[other],other,p).bounds,.003,n+other)
 for hx in [-13000,13000]:
  for hy in [-13000,13000]:
   opts=[]
   for angle in range(0,360,15):
    ca=round(1000*math.cos(math.radians(angle)));sa=round(1000*math.sin(math.radians(angle)));q=m.new_bool_var(n+'screw');opts.append(q);m.add(ca*(b[0] if ca>=0 else b[2])+sa*(b[1] if sa>=0 else b[3])>=ca*hx+sa*hy+math.ceil(3205*math.hypot(ca,sa))).only_enforce_if(q)
   m.add_bool_or(opts)
 for i,(geom,net) in enumerate(own[n]):
  z=start[n];local=[affinity.translate(affinity.rotate(geom,r-z[2],origin=tuple(z[:2])),-z[0],-z[1]) for r in [0,90,180,270]];p=offset_bounds(n,local,'pad'+str(i));m.add(p[0]>=-17250);m.add(p[1]>=-17250);m.add(p[2]<=17250);m.add(p[3]<=17250)
  for idx,(f,ls,key) in enumerate(records):
   if 'top' in ls and key!=net:avoid(p,f,.155,n+'cu'+str(i)+str(idx))
  for idx,f in enumerate(holes):avoid(p,f,.120,n+'hole'+str(i)+str(idx))
m.add_no_overlap_2d(ix,iy)
def ppv(n,label):
 hits=[v['name'] for v in sp.values() if src.get(v['source_component_id'])==n and (v['name']==label or label in v.get('port_hints',[]))];assert len(hits)==1;(label,)=hits
 if n in fp:return [round(x*1000) for x in pin(n,label,fp[n])]
 if (n,label) not in pv:
  x,y,r=vars[n];out=[]
  for k,xy in enumerate([x,y]):
   off=m.new_int_var(-6000,6000,'portoff');v=m.new_int_var(-23000,23000,'port');m.add_element(r,[round(pin(n,label,[0,0,q])[k]*1000) for q in [0,90,180,270]],off);m.add(v==xy+off);out.append(v)
  pv[n,label]=out
 return pv[n,label]
def distance(a,b):
 a,b=ppv(*a),ppv(*b);out=[]
 for k in range(2):
  signed=m.new_int_var(-50000,50000,'signed_distance');m.add(signed==a[k]-b[k]);z=m.new_int_var(0,50000,'distance');m.add_abs_equality(z,signed);out.append(z)
 return sum(out)
active=[]
for c in contract:
 if c['a'] in group and c['b'] in group:
  m.add(distance((c['a'],c['pa']),(c['b'],c['pb']))<=round(c['limit']*1000)-2);active.append(c)
fly=sum(distance(a,b) for a,b in [(('BZ1','_NEG'),('D_BUZZER','anode')),(('D_BUZZER','cathode'),('BZ1','_POS'))]);switch=sum(distance(a,b) for a,b in [(('C_BUZZER','pin1'),('BZ1','_POS')),(('BZ1','_NEG'),('Q_BUZZER','D')),(('Q_BUZZER','S'),('C_BUZZER','pin2'))]);m.add(fly<=13324);m.add(switch<=35399);m.add(distance(('R_BUZZER_GATE','pin2'),('Q_BUZZER','G'))<=5000);m.add(distance(('R_BUZZER_PD','pin1'),('Q_BUZZER','G'))<=5000)
m.minimize(fly+switch+distance(('C_REF','pin1'),('U_DRV','REF')));hints={'C_IO49':[-5.3,.2,0],'Q_BUZZER':[-5.4,2.6,0],'D_BUZZER':[-12.4,-1.8,0],'C_BUZZER':[-16,-3.6,0],'C_REF':[3,8.5,0]}
for n,p in hints.items():
 for v,x in zip(vars[n],[round(p[0]*1000),round(p[1]*1000),p[2]//90]):m.add_hint(v,x)
solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=90;solver.parameters.num_search_workers=8;solver.parameters.log_search_progress=True
(A/'buzzer-model.pbtxt').write_text(str(m.proto))
class Save(cp_model.CpSolverSolutionCallback):
 def on_solution_callback(self):
  p={**fp,**{n:[self.value(x)/1000,self.value(y)/1000,self.value(r)*90] for n,(x,y,r) in vars.items()}};(R/'experiments/usb-coupled/buzzer-poses.json').write_text(json.dumps(p,indent=2)+'\n');print('FEASIBLE',self.objective_value,flush=True);self.stop_search()
s=solver.solve(m,Save());report={'status':solver.status_name(s),'seconds':time.monotonic()-t,'translation_grid_mm':.001,'movable':mov,'fixed':sorted(fp),'hard_MCU_targets':len(active),'flyback_L1_limit_mm':13.324,'switch_L1_limit_mm':35.399,'wire_and_via_obstacles_from_actual_copper':True,'all_foreign_pad_bounding_rectangles_conservative':True,'scope':'local coupon, other components deliberately unplaced','not_global_infeasibility_proof':True};(A/'buzzer-continuous.json').write_text(json.dumps(report,indent=2)+'\n');print(report,flush=True)
