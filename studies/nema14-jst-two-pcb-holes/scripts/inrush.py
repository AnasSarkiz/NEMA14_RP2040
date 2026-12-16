"""NEMA14 JST: VBUS-threshold P-FET in series with C_BULK (inrush fix).
Q_BULK (DMP31D0UFB4-7B, P-ch 30 V): S = PD_VBUS, D = VBULK (C_BULK+, R_VM_H), G = BULK_GATE.
R_BULK_G 100k from PD_VBUS to BULK_GATE, D_BULK_Z 10 V zener from BULK_GATE to GND.
The FET stays off at 5 V (before the PD contract) and turns on as VBUS rises past ~11 V.
usage: python3 inrush.py in.json out.json
"""
import json, sys, copy
d = json.load(open(sys.argv[1]))
P = 'unnamedsubcircuitsubcircuit_source_group_0_connectivity_'
NETS = {
    'GND': (P + 'net0', 'source_net_6'),
    'PD_VBUS': (P + 'net1', 'source_net_7'),
}
sc = {e['name']: e for e in d if e['type'] == 'source_component'}
byid = lambda t, k, v: next(e for e in d if e['type'] == t and e.get(k) == v)

def newnet(name, like='TEMP_NTC'):
    n = copy.deepcopy(byid('source_net', 'name', like))
    key, nid = P + 'net_' + name.lower(), 'source_net_' + name.lower()
    n.update(source_net_id=nid, name=name, subcircuit_connectivity_map_key=key, is_power=(name == 'VBULK'))
    d.append(n); NETS[name] = (key, nid)
newnet('VBULK'); newnet('BULK_GATE')

def strace(tid, port, net, disp):
    key, nid = NETS[net]
    d.append({'type': 'source_trace', 'source_trace_id': tid, 'connected_source_port_ids': [port],
              'connected_source_net_ids': [nid], 'subcircuit_id': 'subcircuit_source_group_0',
              'display_name': disp, 'subcircuit_connectivity_map_key': key})

def retarget(comp, pin, net):
    sp = next(e for e in d if e['type'] == 'source_port' and e['source_component_id'] == sc[comp]['source_component_id'] and e['name'] == pin)
    key, nid = NETS[net]; sp['subcircuit_connectivity_map_key'] = key
    for e in d:
        if e['type'] == 'source_trace' and sp['source_port_id'] in e.get('connected_source_port_ids', []):
            e.update(connected_source_net_ids=[nid], subcircuit_connectivity_map_key=key, display_name=f'.{comp} > .{pin} to net.{net}')
            for s in d:
                if s['type'] == 'schematic_trace' and s.get('source_trace_id') == e['source_trace_id']: s['subcircuit_connectivity_map_key'] = key
    schp = byid('schematic_port', 'source_port_id', sp['source_port_id'])
    # relabel the net label at the end of this pin's stub
    for s in d:
        if s['type'] == 'schematic_trace' and any(ed.get('from_schematic_port_id') == schp['schematic_port_id'] for ed in s['edges']):
            end = s['edges'][-1]['to']; found = False
            for l in d:
                if l['type'] == 'schematic_net_label' and abs(l['anchor_position']['x'] - end['x']) < 1e-6 and abs(l['anchor_position']['y'] - end['y']) < 1e-6:
                    l.update(text=net, source_net_id=nid, subcircuit_connectivity_map_key=key); found = True
            if not found:
                d.append({'type': 'schematic_net_label', 'schematic_net_label_id': f'pro_net_{comp.lower()}_{pin}_{net.lower()}', 'schematic_sheet_id': s['schematic_sheet_id'],
                          'source_net_id': nid, 'subcircuit_connectivity_map_key': key, 'text': net, 'anchor_position': dict(end),
                          'center': {'x': end['x'], 'y': end['y'] + 0.09}, 'anchor_side': 'bottom', 'symbol_name': 'rail_up'})
    return sp

def clone(src, name, pos, rot_from, schpos, sheet, group, edit):
    s0 = sc[src]; sid = s0['source_component_id']
    pc = byid('pcb_component', 'source_component_id', sid)
    schc = byid('schematic_component', 'source_component_id', sid)
    spids = {e['source_port_id'] for e in d if e['type'] == 'source_port' and e['source_component_id'] == sid}
    schpids = {e['schematic_port_id'] for e in d if e['type'] == 'schematic_port' and e.get('source_port_id') in spids}
    mine = [e for e in d if (e.get('source_component_id') == sid and e['type'] in ('source_component', 'source_port', 'pcb_component', 'cad_component', 'schematic_component'))
            or (e.get('pcb_component_id') == pc['pcb_component_id'] and e['type'] not in ('pcb_component', 'cad_component'))
            or (e['type'] == 'schematic_port' and e['schematic_port_id'] in schpids)]
    tag = name.lower(); ids = {}
    for e in mine:
        for k, v in e.items():
            if k.endswith('_id') and isinstance(v, str) and k not in ('subcircuit_id', 'source_group_id', 'schematic_sheet_id', 'schematic_group_id', 'positioned_relative_to_pcb_board_id'):
                ids[v] = f'{v}_{tag}'
    dx, dy = pos[0] - pc['center']['x'], pos[1] - pc['center']['y']
    sdx, sdy = schpos[0] - schc['center']['x'], schpos[1] - schc['center']['y']
    def mv(o, ddx, ddy):
        if isinstance(o, dict):
            if isinstance(o.get('x'), (int, float)) and isinstance(o.get('y'), (int, float)): o['x'] += ddx; o['y'] += ddy
            for v in o.values():
                if isinstance(v, (dict, list)): mv(v, ddx, ddy)
        elif isinstance(o, list):
            for v in o: mv(v, ddx, ddy)
    out = []
    for e in mine:
        n = copy.deepcopy(e)
        for k, v in list(n.items()):
            if isinstance(v, str) and v in ids: n[k] = ids[v]
        t = n['type']
        if t.startswith('schematic'):
            mv(n, sdx, sdy); n['schematic_sheet_id'] = sheet
            if t == 'schematic_component': n['schematic_group_id'] = group
        elif t.startswith('pcb') or t == 'cad_component':
            mv(n, dx, dy)
            if t == 'pcb_component': n['display_offset_x'], n['display_offset_y'] = n['center']['x'], n['center']['y']
            if t == 'pcb_fabrication_note_text': n['text'] = name
        if t == 'source_component': n['name'] = name
        out.append(n)
    edit(out)
    d.extend(out)
    ports = {e['name']: e for e in out if e['type'] == 'source_port'}
    schports = {e['source_port_id']: e for e in out if e['type'] == 'schematic_port'}
    return ports, schports

def first(out, t): return next(e for e in out if e['type'] == t)

# --- schematic geometry on sheet 4 ("04 Stepper motor driver")
S3 = 'schematic_sheet_3'; G3 = 'pro_group_schematic_sheet_3_bank_C_VM'
QX, QY = 15.5, 4.3

def e_fet(out):
    first(out, 'source_component').update(manufacturer_part_number='DMP31D0UFB4-7B', supplier_part_numbers={'jlcpcb': ['C5248911']}, channel_type='p')
    first(out, 'schematic_component').update(symbol_name='p_channel_e_mosfet_transistor_gate_left_drain_top', symbol_display_value='DMP31D0UFB4')
    cad = first(out, 'cad_component')
    for k in ('model_obj_url', 'model_step_url'): cad[k] = cad[k].replace('C154728', 'C5248911')
qp, qs = clone('Q_STATUS_G', 'Q_BULK', (-14.1, -9.1), 0, (QX, QY), S3, G3, e_fet)

def e_res(out):
    first(out, 'schematic_component').update(symbol_display_value='100kΩ')
rp, rs = clone('R_VM_H', 'R_BULK_G', (-12.9, -9.1), 0, (QX - 2.2, QY + 1.4), S3, G3, e_res)

def e_zen(out):
    s = first(out, 'source_component')
    for k in ('resistance', 'display_resistance', 'are_pins_interchangeable'): s.pop(k, None)
    s.update(ftype='simple_diode', manufacturer_part_number='PZU10BL,315', supplier_part_numbers={'jlcpcb': ['C553576']}, are_pins_interchangeable=False)
    for p in out:
        if p['type'] == 'source_port':
            if p['name'] == 'pin1': p.update(name='cathode', port_hints=['cathode', 'neg', 'pin1', '1'])
            else: p.update(name='anode', port_hints=['anode', 'pos', 'pin2', '2'])
    sch = first(out, 'schematic_component'); sch.update(symbol_name='zener_diode_vert', symbol_display_value='10V')
    cad = first(out, 'cad_component')
    for k in ('model_obj_url', 'model_step_url'): cad[k] = cad[k].replace('C25741', 'C553576')
zp, zs = clone('R_VM_H', 'D_BULK_Z', (-12.9, -8.2), 0, (QX - 2.2, QY - 1.2), S3, G3, e_zen)

conn = {
    ('Q_BULK', 'pin1'): 'BULK_GATE', ('Q_BULK', 'pin2'): 'VBULK', ('Q_BULK', 'pin3'): 'PD_VBUS',
    ('R_BULK_G', 'pin1'): 'PD_VBUS', ('R_BULK_G', 'pin2'): 'BULK_GATE',
    ('D_BULK_Z', 'cathode'): 'BULK_GATE', ('D_BULK_Z', 'anode'): 'GND',
}
allp = {'Q_BULK': qp, 'R_BULK_G': rp, 'D_BULK_Z': zp}
alls = {**qs, **rs, **zs}
for (c, pin), net in conn.items():
    sp = allp[c][pin]; sp['subcircuit_connectivity_map_key'] = NETS[net][0]
    strace(f'source_trace_{c.lower()}_{pin}', sp['source_port_id'], net, f'.{c} > .{pin} to net.{net}')

# schematic stubs + labels for every new pin
def stub(c, pin, net):
    sp = allp[c][pin]; schp = alls[sp['source_port_id']]; schp['is_connected'] = True
    x, y = schp['center']['x'], schp['center']['y']
    f = schp.get('facing_direction') or schp.get('side_of_component')
    dxy = {'left': (-0.5, 0), 'right': (0.5, 0), 'up': (0, 0.5), 'top': (0, 0.5), 'down': (0, -0.5), 'bottom': (0, -0.5)}[f]
    ex, ey = x + dxy[0], y + dxy[1]
    key, nid = NETS[net]
    d.append({'type': 'schematic_trace', 'schematic_trace_id': f'pro_trace_{c.lower()}_{pin}', 'schematic_sheet_id': S3,
              'source_trace_id': f'source_trace_{c.lower()}_{pin}', 'subcircuit_connectivity_map_key': key,
              'edges': [{'from': {'x': x, 'y': y}, 'to': {'x': ex, 'y': ey}, 'from_schematic_port_id': schp['schematic_port_id']}], 'junctions': []})
    lab = {'type': 'schematic_net_label', 'schematic_net_label_id': f'pro_net_{c.lower()}_{pin}', 'schematic_sheet_id': S3,
           'source_net_id': nid, 'subcircuit_connectivity_map_key': key, 'text': net,
           'anchor_position': {'x': ex, 'y': ey}, 'center': {'x': ex, 'y': ey}}
    if net == 'GND': lab.update(anchor_side='top', symbol_name='rail_down'); lab['center'] = {'x': ex, 'y': ey - 0.09}
    else: lab['anchor_side'] = {'left': 'right', 'right': 'left', 'up': 'bottom', 'top': 'bottom', 'down': 'top', 'bottom': 'top'}[f]
    d.append(lab)
for (c, pin), net in conn.items(): stub(c, pin, net)
for i, (txt, y) in enumerate((('USB-C inrush: bulk cap switched in above ~11 V', QY + 3.1),
                               ('Q_BULK is off at 5 V before the PD contract: ~11 µF (mostly C_BUCK_IN) at attach, not ~58 µF', QY + 2.65))):
    d.append({'type': 'schematic_text', 'schematic_text_id': f'pro_text_inrush_{i}', 'schematic_sheet_id': S3, 'text': txt,
              'position': {'x': QX - 3.4, 'y': y}, 'rotation': 0, 'font_size': 0.23 if i == 0 else 0.2, 'anchor': 'left', 'color': '#17465b'})

# C_BULK+ and the VM sense divider move to the switched rail
d[:] = [e for e in d if not (e['type'] == 'schematic_trace' and e['schematic_trace_id'] == 'pro_trace_429')]
retarget('C_BULK', 'pin1', 'VBULK')
retarget('R_VM_H', 'pin1', 'VBULK')
json.dump(d, open(sys.argv[2], 'w')); print('ok')
