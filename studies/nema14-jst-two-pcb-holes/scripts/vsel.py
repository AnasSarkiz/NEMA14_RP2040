"""NEMA14 JST: firmware PD voltage selection (CH224A over I2C) and a 9-20 V capable inrush switch.
- U_PD CFG2/SCL and CFG3/SDA join the RP2040 I2C bus (GPIO5/GPIO4, nets renamed I2C_SCL/I2C_SDA).
- D_TVS: SMF18A -> SMF22A (22 V stand-off) so 20 V contracts are allowed.
- Inrush gate: R_BULK_G 100k S-G, D_BULK_CLAMP 6.8 V S-G clamp, D_BULK_Z 5.6 V + R_BULK_T 22k G->GND threshold.
usage: python3 vsel.py in.json out.json
"""
import json, sys, copy
d = json.load(open(sys.argv[1]))
P = 'unnamedsubcircuitsubcircuit_source_group_0_connectivity_'
sc = {e['name']: e for e in d if e['type'] == 'source_component'}
byid = lambda t, k, v: next(e for e in d if e['type'] == t and e.get(k) == v)
net = lambda n: byid('source_net', 'name', n)

# ---- rename the I2C nets
for old, new in (('TEMP_SDA', 'I2C_SDA'), ('TEMP_SCL', 'I2C_SCL')):
    net(old)['name'] = new
    for e in d:
        if e['type'] == 'schematic_net_label' and e['text'] == old: e['text'] = new
        if e['type'] == 'source_trace' and e.get('display_name', '').endswith('net.' + old): e['display_name'] = e['display_name'][:-len(old)] + new
        if e['type'] == 'schematic_text': e['text'] = e['text'].replace(old, new)

def nk(n):
    s = net(n); return s['subcircuit_connectivity_map_key'], s['source_net_id']

def port(comp, pin):
    return next(e for e in d if e['type'] == 'source_port' and e['source_component_id'] == sc[comp]['source_component_id'] and e['name'] == pin)

def strace(tid, sp, n, disp):
    key, nid = nk(n)
    d.append({'type': 'source_trace', 'source_trace_id': tid, 'connected_source_port_ids': [sp['source_port_id']],
              'connected_source_net_ids': [nid], 'subcircuit_id': 'subcircuit_source_group_0',
              'display_name': disp, 'subcircuit_connectivity_map_key': key})

def stub(sheet, comp, pin, n, length=0.6, side=None):
    sp = port(comp, pin); schp = byid('schematic_port', 'source_port_id', sp['source_port_id']); schp['is_connected'] = True
    x, y = schp['center']['x'], schp['center']['y']; f = side or schp.get('facing_direction')
    dx, dy = {'left': (-length, 0), 'right': (length, 0), 'up': (0, length), 'down': (0, -length)}[f]
    key, nid = nk(n); tid = f'source_trace_{comp.lower()}_{pin.lower()}'
    d.append({'type': 'schematic_trace', 'schematic_trace_id': f'pro_trace_{comp.lower()}_{pin.lower()}', 'schematic_sheet_id': sheet,
              'source_trace_id': tid, 'subcircuit_connectivity_map_key': key,
              'edges': [{'from': {'x': x, 'y': y}, 'to': {'x': x + dx, 'y': y + dy}, 'from_schematic_port_id': schp['schematic_port_id']}], 'junctions': []})
    lab = {'type': 'schematic_net_label', 'schematic_net_label_id': f'pro_net_{comp.lower()}_{pin.lower()}', 'schematic_sheet_id': sheet,
           'source_net_id': nid, 'subcircuit_connectivity_map_key': key, 'text': n,
           'anchor_position': {'x': x + dx, 'y': y + dy}, 'center': {'x': x + dx, 'y': y + dy},
           'anchor_side': {'left': 'right', 'right': 'left', 'up': 'bottom', 'down': 'top'}[f]}
    if n == 'GND': lab.update(symbol_name='rail_down', anchor_side='top'); lab['center'] = {'x': x + dx, 'y': y + dy - 0.09}
    d.append(lab)
    return sp, tid

# ---- CH224A I2C
for pin, n in (('CFG2', 'I2C_SCL'), ('CFG3', 'I2C_SDA')):
    sp = port('U_PD', pin); sp['subcircuit_connectivity_map_key'] = nk(n)[0]
    _, tid = stub('schematic_sheet_0', 'U_PD', pin, n, 0.6, 'right')
    strace(tid, sp, n, f'.U_PD > .{pin} to net.{n}')
d.append({'type': 'schematic_text', 'schematic_text_id': 'pro_text_pd_i2c', 'schematic_sheet_id': 'schematic_sheet_0',
          'text': 'CH224A I2C (0x22/0x23) on GPIO4/5: firmware writes reg 0x0A (0=5V 1=9V 2=12V 3=15V 4=20V); 56k on CFG1 = 15 V at power-up',
          'position': {'x': 8.6, 'y': 18.6}, 'rotation': 0, 'font_size': 0.2, 'anchor': 'left', 'color': '#17465b'})

# ---- TVS for 20 V
sc['D_TVS'].update(manufacturer_part_number='SMF22A', supplier_part_numbers={'jlcpcb': ['C169431']})
for e in d:
    if e['type'] == 'schematic_component' and e['source_component_id'] == sc['D_TVS']['source_component_id']: e['symbol_display_value'] = 'SMF22A'

# ---- inrush gate drive for 9-20 V
P2 = P
def newnet(name):
    n = copy.deepcopy(net('BULK_GATE')); n.update(source_net_id='source_net_' + name.lower(), name=name, subcircuit_connectivity_map_key=P2 + 'net_' + name.lower())
    d.append(n)
newnet('BULK_TH')

def clone(src, name, pos, schpos, sheet, edit):
    s0 = sc[src]; sid = s0['source_component_id']
    pc = byid('pcb_component', 'source_component_id', sid); schc = byid('schematic_component', 'source_component_id', sid)
    spids = {e['source_port_id'] for e in d if e['type'] == 'source_port' and e['source_component_id'] == sid}
    schpids = {e['schematic_port_id'] for e in d if e['type'] == 'schematic_port' and e.get('source_port_id') in spids}
    mine = [e for e in d if (e.get('source_component_id') == sid and e['type'] in ('source_component', 'source_port', 'pcb_component', 'cad_component', 'schematic_component'))
            or (e.get('pcb_component_id') == pc['pcb_component_id'] and e['type'] not in ('pcb_component', 'cad_component'))
            or (e['type'] == 'schematic_port' and e['schematic_port_id'] in schpids)]
    tag = name.lower(); ids = {}
    for e in mine:
        for k, v in e.items():
            if k.endswith('_id') and isinstance(v, str) and k not in ('subcircuit_id', 'source_group_id', 'schematic_sheet_id', 'schematic_group_id', 'positioned_relative_to_pcb_board_id'):
                ids[v] = v.rsplit('_' + src.lower(), 1)[0] + '_' + tag if v.endswith('_' + src.lower()) else f'{v}_{tag}'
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
        if t.startswith('schematic'): mv(n, sdx, sdy); n['schematic_sheet_id'] = sheet
        elif t.startswith('pcb') or t == 'cad_component':
            mv(n, dx, dy)
            if t == 'pcb_component': n['display_offset_x'], n['display_offset_y'] = n['center']['x'], n['center']['y']
            if t == 'pcb_fabrication_note_text': n['text'] = name
        if t == 'source_component': n['name'] = name
        out.append(n)
    edit(out); d.extend(out); sc[name] = next(e for e in out if e['type'] == 'source_component')
    return out

def first(out, t): return next(e for e in out if e['type'] == t)

# threshold zener: 10 V -> 5.6 V, anode moves to BULK_TH
z = sc['D_BULK_Z']; z.update(manufacturer_part_number='PZU5.6BL,315', supplier_part_numbers={'jlcpcb': ['C553761']})
for e in d:
    if e['type'] == 'schematic_component' and e['source_component_id'] == z['source_component_id']: e['symbol_display_value'] = '5.6V'
ca = port('D_BULK_Z', 'cathode'); key, nid = nk('BULK_TH'); ca['subcircuit_connectivity_map_key'] = key
for e in d:
    if e['type'] == 'source_trace' and ca['source_port_id'] in e.get('connected_source_port_ids', []):
        e.update(connected_source_net_ids=[nid], subcircuit_connectivity_map_key=key, display_name='.D_BULK_Z > .cathode to net.BULK_TH')
        for t in d:
            if t['type'] == 'schematic_trace' and t.get('source_trace_id') == e['source_trace_id']: t['subcircuit_connectivity_map_key'] = key
for l in d:
    if l['type'] == 'schematic_net_label' and l.get('schematic_net_label_id') == 'pro_net_d_bulk_z_cathode':
        l.update(text='BULK_TH', source_net_id=nid, subcircuit_connectivity_map_key=key)
zc = byid('schematic_component', 'source_component_id', z['source_component_id'])['center']
def e_rt(out):
    first(out, 'source_component').update(resistance=22000, display_resistance='22kΩ', manufacturer_part_number='0402WGF2202TCE', supplier_part_numbers={'jlcpcb': ['C25768']})
    first(out, 'schematic_component').update(symbol_display_value='22kΩ')
    cad = first(out, 'cad_component')
    for k in ('model_obj_url', 'model_step_url'): cad[k] = cad[k].replace('C25741', 'C25768')
clone('R_BULK_G', 'R_BULK_T', (-14.0, -7.7), (zc['x'], zc['y'] - 1.9), 'schematic_sheet_3', e_rt)
def e_cl(out):
    first(out, 'source_component').update(manufacturer_part_number='PZU6.8BL,315', supplier_part_numbers={'jlcpcb': ['C553780']})
    first(out, 'schematic_component').update(symbol_display_value='6.8V')
    cad = first(out, 'cad_component')
    for k in ('model_obj_url', 'model_step_url'): cad[k] = cad[k].replace('C553576', 'C553780')
rgc = byid('schematic_component', 'source_component_id', sc['R_BULK_G']['source_component_id'])['center']
clone('D_BULK_Z', 'D_BULK_CLAMP', (-14.8, -7.7), (rgc['x'] - 1.6, rgc['y']), 'schematic_sheet_3', e_cl)

conn = {('R_BULK_T', 'pin1'): 'BULK_TH', ('R_BULK_T', 'pin2'): 'BULK_GATE', ('D_BULK_CLAMP', 'cathode'): 'PD_VBUS', ('D_BULK_CLAMP', 'anode'): 'BULK_GATE'}
for (c, pin), n in conn.items():
    sp = port(c, pin); sp['subcircuit_connectivity_map_key'] = nk(n)[0]
    _, tid = stub('schematic_sheet_3', c, pin, n, 0.5)
    strace(tid, sp, n, f'.{c} > .{pin} to net.{n}')
for e in d:
    if e['type'] == 'schematic_text' and e['schematic_text_id'] == 'pro_text_inrush_0': e['text'] = 'USB-C inrush: bulk cap switched in at 9-20 V contracts, off at 5 V'
    if e['type'] == 'schematic_text' and e['schematic_text_id'] == 'pro_text_inrush_1': e['text'] = 'Vgs = -(VBUS - 5.6 V) x 100k/122k, clamped at 6.8 V: about -2.8 V at 9 V, -6.8 V at 15-20 V'
json.dump(d, open(sys.argv[2], 'w')); print('ok')
