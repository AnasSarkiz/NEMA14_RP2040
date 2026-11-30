"""Measured local corridor bound and unrouted buzzer-loop lower bounds; not global infeasibility."""
from geometry import *
import importlib.util
from shapely.geometry import box
sys=__import__('sys');sys.path.insert(0,str(R/'scripts'));s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pd=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pd({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
j=json.load(open(A/'candidate.circuit.json'));sc={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};sp={e['source_port_id']:e for e in j if e['type']=='source_port'};pp={e['pcb_port_id']:e for e in j if e['type']=='pcb_port'};pc={e['pcb_component_id']:sc.get(e['source_component_id']) for e in j if e['type']=='pcb_component'};ps={(sc.get(sp[e['source_port_id']]['source_component_id'],''),sp[e['source_port_id']]['name']):e for e in j if e['type']=='pcb_port'};pads={e['pcb_port_id']:e for e in j if e['type']=='pcb_smtpad'};ct={pc[e['pcb_component_id']]:Polygon([(v['x'],v['y']) for v in e['outline']]) for e in j if e['type']=='pcb_courtyard_outline' and e['layer']=='top'};poses=json.load(open(R/'experiments/usb-zones/corrected-poses.json'))
via=next(e for e in j if e.get('pcb_via_id')=='pcb_via_11');cap=pads[ps['C_REF','pin2']['pcb_port_id']];shape=cu.pad_shape(cap);target=.15
# Largest Y passing the real round-via/rect-pad .15 clearance, with same X/orientation.
lo,hi=-2,-1.45
for _ in range(60):
 y=(lo+hi)/2;g=affinity.translate(shape,0,y-poses['C_REF'][1]);gap=g.distance(cu.pad_shape(via))
 if gap>=target:lo=y
 else:hi=y
relative=tr(courts['C_REF'],'C_REF',[0,0,90]).bounds;bulk=ct['C_BULK'].bounds;usb=ct['J_DATA'].bounds;required_bulk_top=lo+relative[1];needed_down=bulk[3]-required_bulk_top;available_down=bulk[1]-usb[3]
# Port hints are resolved on actual native source ports, never guessed MOSFET numbering.
def port(owner,label):
 hits=[q for (n,p),q in ps.items() if n==owner and (label==p or label in sp[q['source_port_id']].get('port_hints',[]))];assert len(hits)==1,(owner,label);return hits[0]
def lower(a,b):return cu.pad_shape(pads[port(*a)['pcb_port_id']]).distance(cu.pad_shape(pads[port(*b)['pcb_port_id']]))
pairs=[('flyback_sink',('BZ1','_NEG'),('D_BUZZER','anode')),('flyback_supply',('D_BUZZER','cathode'),('BZ1','_POS')),('switch_supply',('C_BUZZER','pin1'),('BZ1','_POS')),('switch_drain',('BZ1','_NEG'),('Q_BUZZER','D')),('switch_return',('Q_BUZZER','S'),('C_BUZZER','pin2'))];loops=[{'branch':n,'a':a,'b':b,'optimistic_pad_edge_lower_bound_mm':lower(a,b),'actual_route_available':False} for n,a,b in pairs]
report={'corridor':{'C_REF_GND_via11_gap_mm':shape.distance(cu.pad_shape(via)),'required_mm':.15,'largest_C_REF_center_y_passing_same_X_rotation_mm':lo,'C_REF_current_y_mm':poses['C_REF'][1],'additional_downward_cap_movement_mm':poses['C_REF'][1]-lo,'needed_additional_bulk_down_mm':needed_down,'remaining_bulk_to_Data_USB_courtyard_gap_mm':available_down,'deficit_before_additional_margin_mm':needed_down-available_down,'only_same_X_rotation_and_bulk_down_local_option_ruled_out':True,'not_global_board_infeasibility':True,'no_approval_requested_for_extra_shell_overhang':True},'buzzer_unrouted_lower_bounds':loops,'not_routed_loop_results':True};(A/'measured-limits.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
