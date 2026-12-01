"""Independent actual drilled copper for seven probe ties. Full-board gates retained."""
from pathlib import Path
import json,sys,math,copy,importlib.util
from collections import Counter
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-24';sys.path.insert(0,str(R/'scripts'));from routing_geometry import resolve_copper_nets
s=importlib.util.spec_from_file_location('rect',R/'experiments/probes-round-reserve/rect-geometry.py');mod=importlib.util.module_from_spec(s);s.loader.exec_module(mod);cu=mod.copper
s=importlib.util.spec_from_file_location('eq',R/'experiments/usb-zones/diagnose-equality.py');eq=importlib.util.module_from_spec(s);s.loader.exec_module(eq)
raw=json.load(open(A/'candidate.circuit.json'));assert sum(e['type']=='pcb_trace' for e in raw)==52 and sum(e['type']=='pcb_via' for e in raw)==29;assert sum(e['type']=='source_component' for e in raw)==102;base=json.load(open(R/'artifacts/iteration-21/candidate.circuit.json'));j=resolve_copper_nets(raw);sc={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};sp={e['source_port_id']:e for e in j if e['type']=='source_port'};ports={(sc.get(sp[e['source_port_id']]['source_component_id']),sp[e['source_port_id']]['name']):e for e in j if e['type']=='pcb_port'};pads={e['pcb_port_id']:e for e in j if e['type']=='pcb_smtpad'};ns={e['name']:e['subcircuit_connectivity_map_key'] for e in j if e['type']=='source_net'};st={e['source_trace_id']:e for e in j if e['type']=='source_trace'};ts={st[e['source_trace_id']]['name']:e for e in j if e['type']=='pcb_trace'};boot=json.load(open(R/'experiments/probes-round-reserve/boot.json'));spec=json.load(open(R/'experiments/probes-complete/paths.json'))+boot['paths'];vs={**json.load(open(R/'experiments/probes-complete/vias.json')),'V_TP_BOOT':boot['via']};via_by_name={n:next(e for e in j if e['type']=='pcb_via' and math.dist([e['x'],e['y']],[v['x'],v['y']])<1e-8) for n,v in vs.items()};star=next(e for e in j if e['type']=='pcb_via' and math.dist([e['x'],e['y']],[5.77506715,7.449873])<1e-8);holes=unary_union([cu.pad_shape(e,True) for e in j if e['type'] in ['pcb_hole','pcb_plated_hole','pcb_via']]);native=json.load(open(A/'candidate-native.json'))
# Every pre-existing record, including the corrected logo and all pad/paste
# geometry, is preserved; only new probe copper/vias/ports are appended.
for typ in ['pcb_board','pcb_component','pcb_smtpad','pcb_courtyard_outline','cad_component','pcb_hole','pcb_plated_hole','pcb_silkscreen_path','pcb_silkscreen_text','pcb_solder_paste','pcb_via','pcb_trace']:
 before=[e for e in base if e['type']==typ];after=[e for e in raw if e['type']==typ];eq.assert_records(before,after[:len(before)],typ);assert len(after)==len(before) or typ in ['pcb_component','pcb_via','pcb_trace'],typ
assert len(spec)==16 and len(vs)==9
for p in spec:
 t=ts[p['name']];assert len(t['route'])==len(p['world_points_mm']);assert all(math.dist([q['x'],q['y']],point)<1e-8 and q['width']==p['width_mm'] and q['layer']==p['local_points'][i]['layer'] for i,(q,point) in enumerate(zip(t['route'],p['world_points_mm']))),p['name']
 # Apply the same strict redundant-cache guard to every new fragment too.
 eq.assert_records([next(e for e in raw if e.get('pcb_trace_id')==t['pcb_trace_id'])],[next(e for e in raw if e.get('pcb_trace_id')==t['pcb_trace_id'])],'pcb_trace')

def padref(ref):n,p=ref[1:].split(' > .');q=ports[n,p];return pads[q['pcb_port_id']]
def refport(ref):
 n,p=ref[1:].split(' > .')
 if n in vs or n=='V_STAR_A':
  data=vs.get(n) or json.load(open(R/'experiments/original-process/vias.json'))[n];v=next(v for v in j if v['type']=='pcb_via' and math.dist([v['x'],v['y']],[data['x'],data['y']])<1e-8);return next(q for q in j if q['type']=='pcb_port' and q['pcb_port_id'] in v['pcb_port_ids'] and sp[q['source_port_id']]['name']==p)
 return ports[n,p]
for q in spec:
 trace=ts[q['name']];a,b=refport(q['from']),refport(q['to']);assert trace['subcircuit_connectivity_map_key']==sp[a['source_port_id']]['subcircuit_connectivity_map_key']==sp[b['source_port_id']]['subcircuit_connectivity_map_key'];assert {a['source_port_id'],b['source_port_id']}<=set(st[trace['source_trace_id']]['connected_source_port_ids'])
def graph(net,refs,split_via=None,cut_trace=None):
 key=ns[net];records=[]
 def add(g,ls,m=None):
  g=g.difference(holes)
  for z in getattr(g,'geoms',[g]):
   if z.area>1e-10:records.append((z,set(ls),m))
 refids={padref(ref)['pcb_smtpad_id']:ref for ref in refs}
 for e in j:
  typ=e['type'];actualnet=e.get('subcircuit_connectivity_map_key')
  if typ in ['pcb_smtpad','pcb_plated_hole']:
   port=next((p for p in ports.values() if p['pcb_port_id']==e.get('pcb_port_id')),None);actualnet=sp.get(port.get('source_port_id'),{}).get('subcircuit_connectivity_map_key') if port else None
  if actualnet!=key:continue
  if typ=='pcb_trace' and e['pcb_trace_id']!=cut_trace:
   for a,b in zip(e['route'],e['route'][1:]):
    assert a['layer']==b['layer'];add(LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(min(a['width'],b['width'])/2,quad_segs=96),[a['layer']])
  elif typ=='pcb_smtpad':add(cu.pad_shape(e),[e['layer']],refids.get(e['pcb_smtpad_id']))
  elif typ in ['pcb_via','pcb_plated_hole']:
   ls=e.get('layers',['top','inner1','inner2','bottom']);g=cu.pad_shape(e)
   if e.get('pcb_via_id')==split_via:
    # Keep every actual annulus face, but cut only vertical barrel continuity.
    for layer in ls:add(g,[layer])
   else:add(g,ls)
 parent=list(range(len(records)))
 def find(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 for i,(g,l,_) in enumerate(records):
  for k,(h,o,_) in enumerate(records[:i]):
   if l&o and g.intersection(h).area>1e-10:parent[find(k)]=find(i)
 sets=[{find(i) for i,r in enumerate(records) if r[2]==ref} for ref in refs];assert all(sets),(net,refs)
 return bool(set.intersection(*sets))
contracts=[('TP_SWCLK','SWCLK','.U_MCU > .SWCLK',['V_TP_CLK','V_TP_CLK_PAD']),('TP_SWDIO','SWDIO','.U_MCU > .SWDIO',['V_TP_DIO','V_TP_DIO_PAD']),('TP_RUN','RUN','.U_MCU > .RUN',['V_TP_RUN','V_TP_RUN_PAD']),('TP_3V3','V3V3','.L_BUCK > .pin2',['V_TP_3V3']),('TP_GND','GND','.U_DRV > .EP',['V_STAR_A']),('TP_BOOT_GND','GND','.U_DRV > .EP',['V_TP_BGND_PAD','V_STAR_A'])];contracts.append(('TP_BOOT','BOOT_PAD','.R_BOOT > .pin2',['V_TP_BOOT']));connections=[]
for tp,net,end,barrels in contracts:
 refs=['.'+tp+' > .pin1',end];assert graph(net,refs),(tp,'physical open');cuts=[]
 for name in barrels:
  v=star if name=='V_STAR_A' else via_by_name[name];assert not graph(net,refs,split_via=v['pcb_via_id']),(tp,name,'barrel cut did not break tie');cuts.append(name)
 connections.append({'testpoint':tp,'declared_net':net,'actual_endpoint':end,'drilled_layer_continuity':True,'barrel_only_cut_controls_rejected':cuts})
assert graph('BOOT_PAD',['.TP_BOOT > .pin1','.R_BOOT > .pin2'])
# New ground stubs may join the existing current return only at the actual star
# annulus, not create an earlier shared segment along that return.
base_res=resolve_copper_nets(base);oldground=[]
for e in base_res:
 if e.get('subcircuit_connectivity_map_key')!=ns['GND']:continue
 if e['type']=='pcb_trace':
  for a,b in zip(e['route'],e['route'][1:]):oldground.append((a['layer'],LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(a['width']/2,quad_segs=96)))
star_contact=cu.pad_shape(star).buffer(1e-8)
for name in ['TP_GND_STAR','TP_BGND_BOTTOM','TP_BGND_INNER']:
 t=ts[name]
 for a,b in zip(t['route'],t['route'][1:]):
  g=LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(a['width']/2,quad_segs=96)
  for layer,h in oldground:
   if layer==a['layer']:assert g.intersection(h).difference(star_contact).area<1e-9,(name,'joins current return before star')
c=cu.inspect(A/'candidate.circuit.json');(A/'seven-probe-independent.json').write_text(json.dumps(c,indent=2)+'\n');assert [len(c[k]) for k in ['shorts','clearance_violations','disconnected_nets']]==[0,1,58],{k:len(c[k]) for k in ['shorts','clearance_violations','disconnected_nets']};assert not any(c[k] for k in ['board_edge_violations','drill_spacing_violations','screw_keepout_violations'])
for field in ['shorts','clearance_violations']:
 assert c[field]==cu.inspect(R/'artifacts/iteration-21/candidate.circuit.json')[field]
assert Counter(e['type'] for e in native['routing'])=={'pcb_port_not_connected_error':290,'pcb_trace_too_long_error':1,'pcb_pad_pad_clearance_error':1};assert Counter(e['type'] for e in native['placement'])=={'pcb_component_outside_board_error':2}
profile=json.load(open(A/'process-screen.json'));assert profile['summary']['negative_assumption_adjusted_SMT_margins']==2 and profile['summary']['negative_assumption_adjusted_annular_margins']==0 and profile['summary']['assumption_adjusted_inner_via_rule_failures']==0 and profile['summary']['width_plus_20_percent_shorts']==0 and profile['summary']['width_plus_20_percent_spacing_findings']==1
new_process=[v for v in profile['vias'] if v['pcb_via_id'] in {e['pcb_via_id'] for e in via_by_name.values()}];assert len(new_process)==9 and all(v['hole_pad_mm']==[.3,.55] and v['assumption_adjusted_hole_SMT_clearance_mm']>0 and v['assumption_adjusted_annular_margin_mm']>0 for v in new_process)
summary={'base_commit':'96793eb4a93fd594bc048e217970b4ad2986b2c6','full102_component_comparison':True,'all_placement_original36traces20vias_and_7pads_mask_paste_logo_unchanged':True,'traces_vias':[52,29],'shorts_spacing_open_nets':[0,1,58],'control_three_tie_counts':[0,1,60],'placed_board_counts':[0,1,61],'verified_probe_connections':connections,'remaining_isolated_probe':None,'requires_export_representation_review':True,'original_native4circle_control_fails_keepout':True,'complete_net_routing_not_claimed':True,'remaining_whole_net_opens':[r['net'] for r in c['disconnected_nets']],'native_routing_types':dict(Counter(e['type'] for e in native['routing'])),'native_placement_types':dict(Counter(e['type'] for e in native['placement'])),'native_style_warnings_before_after':[3,0],'all_new_and_existing_trace4ULP_guard_passed':True,'ground_stubs_join_existing_return_only_at_actual_star':True,'new_via_process_margins':new_process,'existing2star_process_failures_retained':True,'ordinary_new_vias_no_fill_cap_planarity_assumption':True,'screw_circle_coverage_proof':'reserve-coverage.json','VREG_gate_retained':True,'not_fabrication_ready':True,'accepted_board_not_promoted':True};(A/'seven-probe-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if k not in ['new_via_process_margins','remaining_whole_net_opens']},indent=2))
