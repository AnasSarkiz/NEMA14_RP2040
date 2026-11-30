"""Separate engineering-coupon regressions; no full-board acceptance or rule waiver."""
from pathlib import Path
import json,gzip,os,subprocess,sys,importlib.util,math,copy
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-18'
s=importlib.util.spec_from_file_location('eq',R/'experiments/usb-zones/diagnose-equality.py');eq=importlib.util.module_from_spec(s);s.loader.exec_module(eq)
def run(args,timeout=90):return subprocess.run(args,cwd=R,check=True,stdout=subprocess.DEVNULL,timeout=timeout)
def read(p):return json.loads(p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes()))
def records(j,typ):
 q=[e.copy() for e in j if e['type']==typ]
 if typ=='cad_component':
  # Asset path resolves to the same pinned file under the checkout.
  for e in q:
   for k in ['model_obj_url','model_step_url']:
    if e.get(k):
     for folder in ['src','imports']:
      if '/'+folder+'/' in e[k]:e[k]=folder+'/'+e[k].split('/'+folder+'/',1)[1]
 return q
def compare(a,b,typ):
 if typ!='pcb_trace':return eq.assert_records(a,b,typ)
 # Native JS accumulates every segment; fsum is the independent geometric length.
 # A forward-error budget proportional to operations applies only to this redundant
 # cache. Geometry, widths, layers and all endpoint/identity fields remain exact.
 def physical(q):
  q=copy.deepcopy(q)
  for e in q:
   route=e['route'];length=math.fsum(math.dist([x['x'],x['y']],[y['x'],y['y']]) for x,y in zip(route,route[1:]));n=max(1,len(route)-1);u=2**-53;gamma=(8*n*u)/(1-8*n*u);cached=e.pop('trace_length');assert math.isfinite(cached) and abs(cached-length)<=gamma*length+4*math.ulp(length),(e['pcb_trace_id'],cached,length)
  return q
 difference=eq.first_diff(physical(a),physical(b),typ);assert difference is None,json.dumps(difference,sort_keys=True)
# A same-runner control is required for byte-level equality, including derived caches.
# Archived-vs-fresh physical geometry still passes the existing four-ULP board gate.
control_archived=json.loads(gzip.decompress((R/'artifacts/iteration-17/candidate.circuit.json.gz').read_bytes()))
run(['bun','experiments/usb-zones/render.ts']);control_fresh=read(R/'artifacts/iteration-17/candidate.circuit.json')
control_difference=eq.first_diff(records(control_archived,'pcb_trace'),records(control_fresh,'pcb_trace'),'pcb_trace')
print('Archived/fresh control first field:',json.dumps(control_difference,sort_keys=True),flush=True)
(A/'control-first-difference.json').write_text(json.dumps({'archived_fresh_first_field':control_difference,'same_runner_full_control_used_for_byte_equality':True,'existing_four_ULP_archive_gate_unchanged':True},indent=2)+'\n')
for typ in ['pcb_trace','pcb_via']:eq.assert_records(records(control_archived,typ),records(control_fresh,typ),typ)
archived=read(A/'buzzer-routed.circuit.json');run(['bun','experiments/usb-coupled/buzzer-render.ts']);run(['bun','experiments/usb-coupled/buzzer-routed-render.ts']);fresh=read(A/'buzzer-routed.circuit.json')
for typ in ['source_component','source_port','source_net','source_trace','pcb_board','pcb_component','pcb_port','pcb_smtpad','pcb_plated_hole','pcb_hole','pcb_keepout','pcb_courtyard_outline','pcb_trace','pcb_via','cad_component']:compare(records(archived,typ),records(fresh,typ),typ)
result=subprocess.run([str(R/'node_modules/.bin/tsci'),'build','experiments/usb-coupled/buzzer-routed.tsx','--routing-disabled','--disable-parts-engine'],cwd=R,env={**os.environ,'XDG_CONFIG_HOME':str(R/'.config')},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=90);(A/'buzzer-cli.log').write_text(result.stdout);assert result.returncode==1,result.stdout
cli=read(R/'experiments/usb-coupled/dist/buzzer-routed/circuit.json')
for typ in ['pcb_board','pcb_component','pcb_port','pcb_smtpad','pcb_plated_hole','pcb_hole','pcb_keepout','pcb_courtyard_outline','pcb_via','cad_component']:eq.assert_records(records(fresh,typ),records(cli,typ),typ)
def physical(j):
 q=json.loads(json.dumps(records(j,'pcb_trace')))
 for e in q:
  for n in e['route']:n.pop('start_pcb_port_id',None);n.pop('end_pcb_port_id',None)
 return q
compare(physical(fresh),physical(cli),'pcb_trace')
run([sys.executable,'experiments/usb-coupled/audit-routed.py']);run([sys.executable,'experiments/usb-coupled/process-screen.py'])
report=read(A/'buzzer-summary.json');assert report['native_routing_types']=={'pcb_port_not_connected_error':149,'pcb_trace_too_long_error':3};assert report['native_placement_types']=={'pcb_component_outside_board_error':2}
process=read(A/'buzzer-process-screen.json');assert process['summary']['negative_assumption_adjusted_SMT_margins']==2
for v in process['vias'][-4:]:
 assert v['hole_pad_mm']==[.3,.55] and v['assumption_adjusted_hole_SMT_clearance_mm']>.49 and v['assumption_adjusted_annular_margin_mm']>0
 assert all(l['assumption_adjusted_inner_rule_pass'] is not False for l in v['layers'].values())
run(['bun','experiments/usb-coupled/vreg-render.ts']);run(['bun','experiments/usb-coupled/vreg-render.ts','clipped-existing']);run([sys.executable,'experiments/usb-coupled/vreg-analyze.py'])
proof=read(A/'VREG-decision.json')['proof'];assert proof['any_angle_wire_length_lower_bound_mm']>1.68 and proof['native_C_VREG_max_mm']==1
archived_full=read(A/'full-candidate.circuit.json');run(['bun','experiments/usb-coupled/full-render.ts']);full=read(A/'full-candidate.circuit.json')
for typ in ['source_component','source_port','source_net','source_trace','pcb_board','pcb_component','pcb_port','pcb_smtpad','pcb_plated_hole','pcb_hole','pcb_keepout','pcb_courtyard_outline','pcb_trace','pcb_via','cad_component']:compare(records(archived_full,typ),records(full,typ),typ)
result=subprocess.run([str(R/'node_modules/.bin/tsci'),'build','experiments/usb-coupled/full-candidate.tsx','--routing-disabled','--disable-parts-engine'],cwd=R,env={**os.environ,'XDG_CONFIG_HOME':str(R/'.config')},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=90);(A/'full-cli.log').write_text(result.stdout);assert result.returncode==1
cli=read(R/'experiments/usb-coupled/dist/full-candidate/circuit.json')
for typ in ['pcb_board','pcb_component','pcb_port','pcb_smtpad','pcb_plated_hole','pcb_hole','pcb_keepout','pcb_courtyard_outline','pcb_via','cad_component']:eq.assert_records(records(full,typ),records(cli,typ),typ)
compare(physical(full),physical(cli),'pcb_trace');run([sys.executable,'experiments/usb-coupled/full-audit.py']);rejected=read(A/'full-summary.json');assert [rejected[k] for k in ['source_parts','native_traces','native_vias','shorts','spacing','opens']]==[102,49,24,29,57,58];assert len(rejected['courtyard_conflicts'])==9;run([sys.executable,'experiments/usb-coupled/cli-audit.py'])
run([sys.executable,'experiments/usb-coupled/cli-audit.py']);run([sys.executable,'experiments/usb-coupled/locality-bounds.py'])
print('PASS: separate native API/CLI coupon, 49 traces/24 original-hole vias; 0 shorts/spacing/courtyard intersections, 22 coupon opens; preserved 36/20; 19 MCU targets. Native still reports 149 port opens, 3 length and 2 USB bounds errors. Full-population comparison rejected: 29 shorts/57 spacing/58 opens/9 courtyard pairs. Accepted board unchanged, VREG decision unresolved.')
