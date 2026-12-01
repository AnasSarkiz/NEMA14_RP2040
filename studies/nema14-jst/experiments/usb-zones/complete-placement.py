"""Stage 4 residual placement around verified MCU/buzzer and fixed power cluster.
Hard retain control-passing locality and newly closed MCU group. Full locality gate is measured unchanged.
"""
from geometry import *
from ortools.sat.python import cp_model
import time,sys,sys
T=time.monotonic();candidate=json.loads((R/'experiments/usb-zones/board-swap-0.89-poses.json').read_text());fp={**fixed(.89),**candidate};remaining=sorted(set(courts)-set(fp));m=cp_model.CpModel();v={};bs={};ix=[];iy=[];pinv={};cost=[]
for n in remaining:
 x=m.new_int_var(-17400,17400,n+'x');y=m.new_int_var(-17400,17400,n+'y');r=m.new_int_var(0,3,n+'r');v[n]=(x,y,r);b=[m.new_int_var(-26000,26000,n+'b'+str(k)) for k in range(4)];bs[n]=b
 for k in range(4):
  off=m.new_int_var(-6000,6000,n+'off'+str(k));m.add_element(r,[(math.floor if k<2 else math.ceil)(tr(courts[n],n,[0,0,rot]).bounds[k]*1000)+(-8 if k<2 else 8) for rot in [0,90,180,270]],off);m.add(b[k]==(x if k%2==0 else y)+off)
 m.add(b[0]>=-17450);m.add(b[1]>=-17450);m.add(b[2]<=17450);m.add(b[3]<=17450)
 w=m.new_int_var(1,12000,n+'w');h=m.new_int_var(1,12000,n+'h');m.add(w==b[2]-b[0]);m.add(h==b[3]-b[1]);ix.append(m.new_interval_var(b[0],w,b[2],n+'ix'));iy.append(m.new_interval_var(b[1],h,b[3],n+'iy'))
 for hx in [-13000,13000]:
  for hy in [-13000,13000]:
   opts=[]
   for angle in range(0,360,15):
    ca=round(1000*math.cos(math.radians(angle)));sa=round(1000*math.sin(math.radians(angle)));q=m.new_bool_var(n+'screw');opts.append(q);m.add(ca*(b[0] if ca>=0 else b[2])+sa*(b[1] if sa>=0 else b[3])>=ca*hx+sa*hy+math.ceil(3220*math.hypot(ca,sa))).only_enforce_if(q)
   m.add_bool_or(opts)
 for name,p in fp.items():
  f=tr(courts[name],name,p).bounds;opts=[m.new_bool_var(n+name+str(k)) for k in range(4)];m.add(b[2]<=math.floor(f[0]*1000)-12).only_enforce_if(opts[0]);m.add(b[0]>=math.ceil(f[2]*1000)+12).only_enforce_if(opts[1]);m.add(b[3]<=math.floor(f[1]*1000)-12).only_enforce_if(opts[2]);m.add(b[1]>=math.ceil(f[3]*1000)+12).only_enforce_if(opts[3]);m.add_bool_or(opts)
m.add_no_overlap_2d(ix,iy)
def pp(n,pn):
 if n in fp:return [round(z*1000) for z in pin(n,pn,fp[n])]
 if (n,pn) not in pinv:
  x,y,r=v[n];out=[]
  for k,z in enumerate([x,y]):
   off=m.new_int_var(-6000,6000,'off');q=m.new_int_var(-26000,26000,n+pn+str(k));m.add_element(r,[round(pin(n,pn,[0,0,t])[k]*1000) for t in [0,90,180,270]],off);m.add(q==z+off);out.append(q)
  pinv[n,pn]=out
 return pinv[n,pn]
retained=[];inherited=[];assumptions={}
for c in contract:
 a,z=ports[c['a'],c['pa']],ports[c['b'],c['pb']];old=sum(abs(x-y) for x,y in zip(a,z));hard=old<=c['limit']+1e-6 or (c['a'] in group and c['b'] in group) or c['a'].startswith(('D_BUZZER','Q_BUZZER','C_BUZZER','R_BUZZER')) or c['b'].startswith(('BZ1','Q_BUZZER'))
 p,z=pp(c['a'],c['pa']),pp(c['b'],c['pb']);ds=[]
 for k in range(2):
  signed=m.new_int_var(-60000,60000,'signed_distance');m.add(signed==p[k]-z[k]);d=m.new_int_var(0,60000,'distance');m.add_abs_equality(d,signed);ds.append(d)
 if '--diagnose-targets' in sys.argv:
  slack=m.new_int_var(0,60000,'unchanged_target_excess');m.add(slack>=sum(ds)-round(c['limit']*1000)+3);cost.append(slack*1000)
 elif hard and '--physical-only' not in sys.argv:
  lit=m.new_bool_var('locality_'+str(len(retained)));m.add(sum(ds)<=round(c['limit']*1000)-3).only_enforce_if(lit);m.add_assumption(lit);assumptions[lit.index]=c;retained.append(c)
 else:inherited.append(c)
 cost.extend([d*c.get('weight',1) for d in ds])
m.minimize(sum(cost));solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=60;solver.parameters.num_search_workers=8;solver.parameters.log_search_progress=(os.getenv("ZONE_SOLVER_LOG")=="1")
class Save(cp_model.CpSolverSolutionCallback):
 def on_solution_callback(self):
  ps={**fp,**{n:[self.value(x)/1000,self.value(y)/1000,self.value(r)*90] for n,(x,y,r) in v.items()}};(R/('experiments/usb-zones/diagnostic-poses.json' if '--diagnose-targets' in sys.argv else 'experiments/usb-zones/physical-poses.json' if '--physical-only' in sys.argv else 'experiments/usb-zones/full-poses.json')).write_text(json.dumps(ps,indent=2)+'\n');print('full feasible',self.objective_value,flush=True)
solver.parameters.log_search_progress=('--log' in sys.argv)
s=solver.solve(m,Save());report={'infeasible_locality_core':[assumptions[i] for i in solver.sufficient_assumptions_for_infeasibility()] if s==cp_model.INFEASIBLE else [],'status':solver.status_name(s),'seconds':time.monotonic()-T,'hard_locality':retained,'inherited_failed_targets_still_measured':inherited,'remaining_parts':remaining,'fixed_poses':fp,'no_complete_gate_or_copper_acceptance':True,'physical_only_diagnostic':('--physical-only' in sys.argv)};(A/('residual-diagnostic.json' if '--diagnose-targets' in sys.argv else 'residual-physical.json' if '--physical-only' in sys.argv else 'residual-placement.json')).write_text(json.dumps(report,indent=2)+'\n');print(solver.status_name(s),flush=True)
