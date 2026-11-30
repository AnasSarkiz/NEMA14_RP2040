"""Native-landmark local group model: 0.001 mm free translations, four rotations.
Not a whole-board packing search. No geometry, electrical target or rule relaxed.
"""
from geometry import *
from ortools.sat.python import cp_model
import time,sys
board_mode='--board' in sys.argv;overhang=float(sys.argv[sys.argv.index('--overhang')+1]) if '--overhang' in sys.argv else .89
if board_mode:
 group=group+['BZ1'];controls={n:tr(courts[n],n,p) for n,p in fixed(overhang).items()}
 for i,(n,g) in enumerate(controls.items()):
  for k,h in list(controls.items())[i+1:]:
   if g.intersection(h).area>1e-7:raise RuntimeError('Fixed controls overlap: '+n+' / '+k+'; this is not a feasible board zone')
T=time.monotonic();m=cp_model.CpModel();v={};ix=[];iy=[];bs={};target=[];pinv={}
if '--north-only' in sys.argv:group=['U_MCU','R_DM','R_DP','C_IO49','C_DV50','C_ADC','C_USB','C_VREG_IN','C_VREG_OUT']
for n in group:
 x=m.new_int_var((-17400 if board_mode else -8500),(17400 if board_mode else 8500),n+'x');y=m.new_int_var((-17400 if board_mode else -8500),(17400 if board_mode else 8500),n+'y');r=m.new_int_var(0,3,n+'r');v[n]=(x,y,r)
 if n=='U_MCU' and not board_mode:m.add(x==0);m.add(y==0);m.add(r==0)
 b=[m.new_int_var(-26000,26000,n+'b'+str(k)) for k in range(4)];bs[n]=b
 for k in range(4):
  off=m.new_int_var(-6000,6000,n+'offset'+str(k));values=[(math.floor if k<2 else math.ceil)(tr(courts[n],n,[0,0,rot]).bounds[k]*1000)+(-8 if k<2 else 8) for rot in [0,90,180,270]];m.add_element(r,values,off);m.add(b[k]==(x if k%2==0 else y)+off)
 w=m.new_int_var(1,12000,n+'w');h=m.new_int_var(1,12000,n+'h');m.add(w==b[2]-b[0]);m.add(h==b[3]-b[1]);ix.append(m.new_interval_var(b[0],w,b[2],n+'ix'));iy.append(m.new_interval_var(b[1],h,b[3],n+'iy'))
if board_mode:
 for n,b in bs.items():
  m.add(b[0]>=-17450);m.add(b[1]>=-17450);m.add(b[2]<=17450);m.add(b[3]<=17450)
  for hx in [-13000,13000]:
   for hy in [-13000,13000]:
    options=[]
    for angle in range(0,360,15):
     ca=round(1000*math.cos(math.radians(angle)));sa=round(1000*math.sin(math.radians(angle)));lit=m.new_bool_var(n+'screw');options.append(lit);projection=ca*(b[0] if ca>=0 else b[2])+sa*(b[1] if sa>=0 else b[3]);m.add(projection>=ca*hx+sa*hy+math.ceil(3220*math.hypot(ca,sa))).only_enforce_if(lit)
    m.add_bool_or(options)
 for n,p in fixed(overhang).items():
  f=tr(courts[n],n,p).bounds
  for name,b in bs.items():
   opts=[m.new_bool_var(name+n+str(k)) for k in range(4)];m.add(b[2]<=math.floor(f[0]*1000)-12).only_enforce_if(opts[0]);m.add(b[0]>=math.ceil(f[2]*1000)+12).only_enforce_if(opts[1]);m.add(b[3]<=math.floor(f[1]*1000)-12).only_enforce_if(opts[2]);m.add(b[1]>=math.ceil(f[3]*1000)+12).only_enforce_if(opts[3]);m.add_bool_or(opts)
m.add_no_overlap_2d(ix,iy)
def pp(n,pn):
 if (n,pn) not in pinv:
  x,y,r=v[n];out=[]
  for k,z in enumerate([x,y]):
   off=m.new_int_var(-6000,6000,n+pn+'off'+str(k));q=m.new_int_var(-26000,26000,n+pn+str(k));m.add_element(r,[round(pin(n,pn,[0,0,t])[k]*1000) for t in [0,90,180,270]],off);m.add(q==z+off);out.append(q)
  pinv[n,pn]=out
 return pinv[n,pn]
for c in contract:
 if c['a'] not in group or c['b'] not in group:continue
 p,z=pp(c['a'],c['pa']),pp(c['b'],c['pb']);d=[]
 for k in range(2):
  q=m.new_int_var(0,30000,'distance');m.add_abs_equality(q,p[k]-z[k]);d.append(q)
 m.add(sum(d)<=round(c['limit']*1000)-5);target.append(c)
lo=[m.new_int_var((-26000 if board_mode else -13000),0,'lo') for k in range(2)];hi=[m.new_int_var(0,(26000 if board_mode else 13000),'hi') for k in range(2)]
for k in range(2):m.add_min_equality(lo[k],[b[k] for b in bs.values()]);m.add_max_equality(hi[k],[b[k+2] for b in bs.values()])

if not board_mode:m.minimize(sum(hi[k]-lo[k] for k in range(2)))
solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=60;solver.parameters.num_search_workers=8
suffix=('board-'+('swap-' if os.getenv('ZONE_USB_SWAP')=='1' else '')+str(overhang)) if board_mode else 'north' if '--north-only' in sys.argv else 'continuous'
class Save(cp_model.CpSolverSolutionCallback):
 def on_solution_callback(self):
  poses={n:[self.value(x)/1000,self.value(y)/1000,self.value(r)*90] for n,(x,y,r) in v.items()};(R/f'experiments/usb-zones/{suffix}-poses.json').write_text(json.dumps(poses,indent=2)+'\n');print(suffix,'feasible',self.objective_value,flush=True)
  if board_mode:self.stop_search()
s=solver.solve(m,Save());report={'status':solver.status_name(s),'seconds':time.monotonic()-T,'translation_quantization_mm':.001,'rotations_deg':[0,90,180,270],'parts':group,'targets':target,'native_copper_checked':False,'board_mode':board_mode,'shell_overhang_mm':overhang if board_mode else None,'model_not_global_board_proof':True};(A/f'{suffix}-group.json').write_text(json.dumps(report,indent=2)+'\n');print(solver.status_name(s),flush=True)
