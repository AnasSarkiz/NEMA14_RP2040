"""Independent tolerance, electrical provenance and bottom-probe checks. Run from the project root."""
import itertools,json,math
from pathlib import Path
root=Path("mechanical/compact")
read=lambda f:json.loads(Path(f).read_text())
board=read(root/"board.circuit.json")
def types(j,k):return [r for r in j if r["type"]==k]
# Check the compact board, including the two reviewed V3V3 segments.
pcb, = types(board,'pcb_board')
assert (pcb['width'],pcb['height'],pcb['num_layers']) == (31.4,31.4,4)
expected_seeds=sorted(seed['id'] for seed in read(root/'seed-geometry.json'))
assert len(expected_seeds)==2
physical = types(board,'pcb_trace')
saved=read(root/'reviewed-copper.json')
authored=[t for t in physical if not t['pcb_trace_id'].startswith('compact_routed_trace_')]
source = {t['source_trace_id']:t for t in types(board,'source_trace')}
named = {source[t['source_trace_id']].get('name'):t for t in authored if t['pcb_trace_id'] not in expected_seeds}
assert set(expected_seeds).issubset(t['pcb_trace_id'] for t in physical)
signals = read('src/compact/routed-signals.json')
pickup=named['KELVIN_A_POS']
pickup_route=pickup['route']
pickup_ports=[pickup_route[0]['start_pcb_port_id'],pickup_route[-1]['end_pcb_port_id']]
ends=[next(p for p in types(board,'pcb_port') if p['pcb_port_id']==pid) for pid in pickup_ports]
assert set(source[pickup['source_trace_id']]['connected_source_port_ids'])=={p['source_port_id'] for p in ends}
assert all(math.hypot(end['x']-pt['x'],end['y']-pt['y'])<1e-5 for end,pt in zip(ends,[pickup_route[0],pickup_route[-1]]))
assert all(pt['route_type']=='wire' and pt['layer']=='top' and abs(pt['width']-.16)<1e-6 for pt in pickup_route)
layered_signals = [signal for signal in signals if signal.get('reviewedCopper')]
assert len(authored) + len(layered_signals) == len(expected_seeds) + len(signals) + 1
assert len(physical)==len(authored)+len(saved['tracks'])
# Build physical connected components from actual native endpoints, including
# three-terminal nets that need two separate copper branches.
nets_by_name={n['name']:n['source_net_id'] for n in types(board,'source_net')}
pin_by_id={p['source_port_id']:p for p in types(board,'source_port')}
part_by_id={p['source_component_id']:p['name'] for p in types(board,'source_component')}
# The USB shells overhang the board. Their printed outlines end on the board.
for name in ('J_PD', 'J_DATA'):
    usb, = [c for c in types(board, 'pcb_component') if part_by_id.get(c.get('source_component_id')) == name]
    marks = [m for m in types(board, 'pcb_silkscreen_path') if m.get('pcb_component_id') == usb['pcb_component_id']]
    assert len(marks) == 4
    front = max(p['y'] + m['stroke_width'] / 2 for m in marks for p in m['route'])
    assert pcb['center']['y'] + pcb['height'] / 2 - front >= 0.25 - 1e-6, name

def selector(port):
    pin=pin_by_id[port['source_port_id']]
    return f".{part_by_id[pin['source_component_id']]} > .{pin['name']}"
links={}
for signal in signals:
    branch_name = 'ROUTE_' + signal.get('branch',signal['net'])
    if signal.get('reviewedCopper'):
        import sys
        from shapely.geometry import Point
        sys.path.insert(0, str(Path('scripts').resolve()))
        from importlib import import_module
        pad_shape = import_module('inspect-copper').pad_shape
        branch, = [t for t in source.values() if t.get('name') == branch_name]
        legs = [t for t in physical if t['source_trace_id'] == branch['source_trace_id']]
        assert len(legs) > 1 and branch_name not in named
        for leg in legs:
            assert all(p['route_type']=='wire' and abs(p['width']-signal['width'])<1e-6 for p in leg['route'])
        ends = [legs[0]['route'][0], legs[-1]['route'][-1]]
        ports = [next(p for p in types(board, 'pcb_port') if p['pcb_port_id'] == end[key])
                 for end,key in zip(ends, ('start_pcb_port_id','end_pcb_port_id'))]
        for port,end in zip(ports,ends):
            lands = [p for p in types(board, 'pcb_smtpad') if p.get('pcb_port_id') == port['pcb_port_id'] and p['layer'] == end['layer']]
            assert any(pad_shape(land).covers(Point(end['x'],end['y'])) for land in lands)
        assert {selector(p) for p in ports} == {signal['from'],signal['to']}
        pair = {p['source_port_id'] for p in ports}
        assert pair == set(branch['connected_source_port_ids'])
        links.setdefault(signal['net'],[]).append(pair)
        continue
    trace=named[branch_name]
    route=trace['route']
    ends=[route[0]['start_pcb_port_id'],route[-1]['end_pcb_port_id']]
    ports=[next(p for p in types(board,'pcb_port') if p['pcb_port_id']==pid) for pid in ends]
    assert all(p['route_type']=='wire' and p['layer']=='top' and abs(p['width']-signal['width'])<1e-6 for p in route)
    assert all(math.hypot(port['x']-point['x'],port['y']-point['y'])<1e-5 for port,point in zip(ports,[route[0],route[-1]]))
    for port,point in zip(ports,[route[0],route[-1]]):
        assert point['layer'] in port['layers']
        assert any(pad.get('pcb_port_id')==port['pcb_port_id'] and
                   (pad.get('layer')==point['layer'] or point['layer'] in pad.get('layers',[]))
                   for pad in types(board,'pcb_smtpad')+types(board,'pcb_plated_hole'))
    assert [selector(p) for p in ports]==[signal['from'],signal['to']]
    pair={p['source_port_id'] for p in ports}
    assert pair==set(source[trace['source_trace_id']]['connected_source_port_ids'])
    links.setdefault(signal['net'],[]).append(pair)
for name,edges in links.items():
    intended={p for t in source.values() if nets_by_name[name] in t.get('connected_source_net_ids',[]) for p in t['connected_source_port_ids']}
    reached={next(iter(edges[0]))}
    for _ in edges:
        for edge in edges:
            if reached & edge:reached.update(edge)
    assert reached==intended and all(edge<=reached for edge in edges),f"Open or misassigned copper on {name}"
# Reconcile the reviewed layer assignment and barrel stack with native records.
layered={r['pcb_trace_id']:r for r in physical}
for i,t in enumerate(saved['tracks']):
    r=layered[f'compact_routed_trace_{i}']
    assert r['source_net_id']==nets_by_name[t['net']]
    assert all(p['route_type']=='wire' and p['layer']==t['layer'] and p['width']==t['width'] for p in r['route'])
    assert [[p['x'],p['y']] for p in r['route']]==t['points']
assert (pcb['min_via_pad_diameter'], pcb['min_via_hole_diameter']) == (0.45, 0.30)
vias=types(board,'pcb_via')
assert len(vias)==len(saved['vias'])
for v,w in zip(vias,saved['vias']):
    assert [v['x'],v['y']]==w['at'] and v['source_net_id']==nets_by_name[w['net']]
    assert (v['outer_diameter'], v['hole_diameter']) == (w['outer'], w['hole'])
    assert math.isfinite(v['outer_diameter']) and v['outer_diameter'] >= pcb['min_via_pad_diameter']
    assert v['hole_diameter'] == pcb['min_via_hole_diameter']
    assert v['layers']==['top','inner1','inner2','bottom'] and v['through_hole']
pours = {p['pcb_copper_pour_id']: p for p in types(board, 'pcb_copper_pour')}
expected_layers = [shape.get('layer', 'inner1') for shape in saved['plane']]
assert set(expected_layers) == {'inner1', 'inner2', 'bottom'}
assert len(pours) == len(saved['plane']) == len(types(board, 'pcb_copper_pour'))
for index, (shape, layer) in enumerate(zip(saved['plane'], expected_layers)):
    pour = pours[f'compact_ground_{index}']
    assert pour['layer'] == layer and pour['source_net_id'] == nets_by_name['GND']
    assert pour['shape'] == 'brep' and pour['covered_with_solder_mask']
    boundary = pour['brep_shape']
    rings = [boundary['outer_ring'], *boundary['inner_rings']]
    coordinates = [[[v['x'], v['y']] for v in ring['vertices']] for ring in rings]
    assert coordinates == [shape['outer'], *shape['holes']], f'Ground boundary mismatch on {layer}'
print(f"31.4 mm development board: {len(physical)} traces and {len(vias)} through vias. The independent copper audit measures net closure.")
def bom(j):
    return {e['name']:{k:e[k]for k in ('manufacturer_part_number','resistance','capacitance','inductance','supplier_part_numbers') if k in e} for e in types(j,'source_component')}
def logical(j):
    src={v['source_component_id']:v['name']for v in types(j,'source_component')}
    ns={v['source_net_id']:v['name']for v in types(j,'source_net')}
    ps={v['source_port_id']:(src[v['source_component_id']],v['name']) for v in types(j,'source_port')}
    return sorted({(part,p,ns[n])for e in types(j,'source_trace')for pin in e.get('connected_source_port_ids',[])for n in e.get('connected_source_net_ids',[])for part,p in [ps[pin]]})
def rounded_margin(y,z,width,height,r):
    a,b=abs(y)-width/2+r,abs(z)-height/2+r
    return r-math.hypot(max(a,0),max(b,0))-min(max(a,b),0)
# Screening bounds: .15 lost at each cut edge, .30 registration, .20 housing growth across either dimension.
housing=min(rounded_margin(y,z,6.5-.3,4.3-.3,.2)for y in (-2.9,2.9) for z in (-1.8,1.8))
jaw=min(rounded_margin(y,z,8.1-.3,2.5-.3,.15) for y in (-3.75,3.75) for z in (-.95,.95))
def profile_area(shapes):
    # Integrate horizontal interval unions, 0.001 mm Z slices.
    total=0
    for i in range(8000):
        z=abs((i+.5)*.001-4); spans=[]
        for center,w,h,r in shapes:
            if z>=h/2:continue
            half=w/2-r+math.sqrt(max(0,r*r-max(z-(h/2-r),0)**2))
            spans.append((center-half,center+half))
        limit=-math.inf
        for lo,hi in sorted(spans):
            total+=max(0,hi-max(limit,lo))*.001;limit=max(limit,hi)
    return total
throat=(0,6.5,4.3,.2)
areas={k:round(profile_area(v),3)for k,v in {'prior_finger_window':[(0,15.5,7.3,1)],'finger_scallops':[throat,(-4.85,5.8,7.3,.35),(4.85,5.8,7.3,.35)],'service_tool':[throat,(0,8.1,2.5,.15)]}.items()}
names={e['source_component_id']:e['name']for e in types(board,'source_component')}
parts={names[e['source_component_id']]:e for e in types(board,'pcb_component')}
marks=read("src/compact/bottom-probe-labels.json");assert len(marks)==7
for m in marks:
    c=parts[m['name']];assert c['layer']=='bottom'
    x,y=c['center'].values()
    assert not any(math.hypot(e.get('x',999)-x,e.get('y',999)-y)<.01 for e in types(board,'pcb_solder_paste') if e.get('layer')=='bottom')
assert len([e for e in types(board,'pcb_hole') if not e.get('pcb_component_id')])==2
assert len(types(board,'source_net'))==70 and len(logical(board))==336
for name in ['U_ENCODER','C_ENCODER','C_ENCODER_BULK']:assert parts[name]['do_not_place']
changed_bom={};old=read('artifacts/final-source.circuit.json');a,b=bom(old),bom(board)
for n in sorted(set(a)|set(b)):
    if a.get(n)!=b.get(n):changed_bom[n]={'canonical':a.get(n),'compact':b.get(n)}
bounds=read(root/"fitted-bounds.json")
def overlap(a,b):
    v=[max(q[0]-r[1],r[0]-q[1])for q,r in zip(a,b)]
    return math.hypot(*(max(i,0)for i in v)) if max(v)>0 else max(v)
pairs=[(a,b)for a,b in itertools.combinations(bounds,2)if overlap(bounds[a],bounds[b])<-.001]
assert not pairs and housing>0 and jaw>0
# Cases beyond the grip tip are wider only after X=21.0, fully outside the wall.
tool_sweeps=[[[15.3825,31.4],[-7.3,-6.5],[8.85,10.05]],[[15.3825,31.4],[-1.5,-.7],[8.85,10.05]]]
tool_gap=min((overlap(q,b),n)for q in tool_sweeps for n,b in bounds.items())
seat_gap=min((overlap([[12.0325,27.0325],[-6.5,-1.5],[8.05,10.85]],b),n)for n,b in bounds.items()if n!='J_MOTOR')
assert min(tool_gap[0],seat_gap[0])>0
receipt={'logical_nets':len(types(board,'source_net')),'connected_pin_net_assignments':len(logical(board)),'fitted_models':len(bounds),'source_components':len(parts),'canonical_bom_delta':changed_bom,'canonical_pin_net_delta':{'added':sorted(set(logical(board))-set(logical(old))),'removed':sorted(set(logical(old))-set(logical(board)))},'window_areas_mm2':areas,'removed_area_reduction_percent':round(100*(1-areas['service_tool']/areas['prior_finger_window']),2),'housing_margin_after_error_mm':housing,'open_tool_margin_after_error_mm':jaw,'wall_ligaments_to_crown_local_seam_near_far_mm':[15.8-9.45-2.15,9.45-2.15-6.20,17.5-4-4.05,17.5+4-4.05],'tool_working_end_to_any_body_mm':tool_gap,'housing_to_other_fitted_bodies_mm':seat_gap,'solid_body_overlaps':pairs,'plain_housing_width_mm':5,'tabbed_housing_width_mm':7,'seated_housing_recess_mm':.4675,'grip_bite_mm':1.65,'wire_clearance_to_push_shoulder_mm':.25,'mechanical_status':'Straight approach screened; actual tool friction, housing tolerances, hand access, force, cable slack and motor rear interface require a bench check.'}
(root/'checks.json').write_text(json.dumps(receipt,indent=2)+'\n')
print({k:v for k,v in receipt.items()if k not in ['canonical_bom_delta','canonical_pin_net_delta']})
