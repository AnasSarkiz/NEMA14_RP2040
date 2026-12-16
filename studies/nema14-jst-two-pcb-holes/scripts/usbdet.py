"""NEMA14 JST: restore DATA_VBUS detection on GPIO23 and move the RGB anode to 3V3.
usage: python3 usbdet.py in.json out.json
"""
import json, sys, copy
d = json.load(open(sys.argv[1]))
P = 'unnamedsubcircuitsubcircuit_source_group_0_connectivity_'
K_GND, K_3V3, K_DVB = P + 'net0', P + 'net12', P + 'net4'
N_GND, N_3V3, N_DVB = 'source_net_6', 'source_net_8', 'source_net_10'
K_DP, N_DP = P + 'net_data_present', 'source_net_data_present'

byid = lambda t, k, v: next(e for e in d if e['type'] == t and e.get(k) == v)
sc = {e['name']: e for e in d if e['type'] == 'source_component'}

# ---- new net DATA_PRESENT
tn = copy.deepcopy(byid('source_net', 'name', 'TEMP_NTC'))
tn.update(source_net_id=N_DP, name='DATA_PRESENT', subcircuit_connectivity_map_key=K_DP)
d.append(tn)

def strace(tid, port, net, key, disp):
    d.append({'type': 'source_trace', 'source_trace_id': tid, 'connected_source_port_ids': [port],
              'connected_source_net_ids': [net], 'subcircuit_id': 'subcircuit_source_group_0',
              'display_name': disp, 'subcircuit_connectivity_map_key': key})

def schtrace(tid, sheet, st, key, a, b, port):
    d.append({'type': 'schematic_trace', 'schematic_trace_id': tid, 'schematic_sheet_id': sheet,
              'source_trace_id': st, 'subcircuit_connectivity_map_key': key,
              'edges': [{'from': {'x': a[0], 'y': a[1]}, 'to': {'x': b[0], 'y': b[1]}, 'from_schematic_port_id': port}],
              'junctions': []})

def label(lid, sheet, net, key, text, at, side, sym=None):
    c = {'x': at[0], 'y': at[1] + (0.09 if sym == 'rail_up' else -0.09 if sym == 'rail_down' else 0)}
    e = {'type': 'schematic_net_label', 'schematic_net_label_id': lid, 'schematic_sheet_id': sheet,
         'source_net_id': net, 'subcircuit_connectivity_map_key': key, 'text': text,
         'anchor_position': {'x': at[0], 'y': at[1]}, 'center': c, 'anchor_side': side}
    if sym: e['symbol_name'] = sym
    d.append(e)

# ---- clone R_NTC twice as the 5.1k/5.1k divider
src = sc['R_NTC']; sid = src['source_component_id']
pcid = byid('pcb_component', 'source_component_id', sid)['pcb_component_id']
schc = byid('schematic_component', 'source_component_id', sid)
spids = {e['source_port_id'] for e in d if e['type'] == 'source_port' and e['source_component_id'] == sid}
schpids = {e['schematic_port_id'] for e in d if e['type'] == 'schematic_port' and e.get('source_port_id') in spids}
mine = [e for e in d if (e.get('source_component_id') == sid and e['type'] in ('source_component', 'source_port', 'pcb_component', 'cad_component', 'schematic_component'))
        or (e.get('pcb_component_id') == pcid and e['type'] != 'pcb_component' and e['type'] != 'cad_component')
        or (e['type'] == 'schematic_port' and e['schematic_port_id'] in schpids)]
IDK = [k for e in mine for k, v in e.items() if k.endswith('_id') and isinstance(v, str)]

def clone(name, pos, schpos, nets):
    tag = name.lower()
    ids = {}
    for e in mine:
        for k, v in e.items():
            if k.endswith('_id') and isinstance(v, str) and k not in ('subcircuit_id', 'source_group_id', 'schematic_sheet_id', 'schematic_group_id', 'positioned_relative_to_pcb_board_id'):
                ids[v] = f'{v}_{tag}'
    dx, dy = pos[0] - (-7.66), pos[1] - (-6.945)
    sdx, sdy = schpos[0] - schc['center']['x'], schpos[1] - schc['center']['y']
    out = []
    def mv(o, ddx, ddy):
        if isinstance(o, dict):
            if isinstance(o.get('x'), (int, float)) and isinstance(o.get('y'), (int, float)):
                o['x'] += ddx; o['y'] += ddy
            for k, v in o.items():
                if isinstance(v, (dict, list)): mv(v, ddx, ddy)
        elif isinstance(o, list):
            for v in o: mv(v, ddx, ddy)
    for e in mine:
        n = copy.deepcopy(e)
        for k, v in list(n.items()):
            if isinstance(v, str) and v in ids: n[k] = ids[v]
        t = n['type']
        if t.startswith('schematic'):
            mv(n, sdx, sdy); n['schematic_sheet_id'] = 'schematic_sheet_1'
            n.pop('schematic_group_id', None)
            if t == 'schematic_component': n['schematic_group_id'] = 'pro_group_schematic_sheet_1_sense'; n['symbol_display_value'] = '5.1kΩ'
        elif t.startswith('pcb') or t == 'cad_component':
            mv(n, dx, dy)
            if t == 'pcb_component':
                n['display_offset_x'] = n['center']['x']; n['display_offset_y'] = n['center']['y']
            if t == 'pcb_fabrication_note_text': n['text'] = name
            if t == 'cad_component':
                n['model_obj_url'] = n['model_obj_url'].replace('C25741', 'C25905'); n['model_step_url'] = n['model_step_url'].replace('C25741', 'C25905')
        if t == 'source_component':
            n.update(name=name, manufacturer_part_number='0402WGF5101TCE', supplier_part_numbers={'jlcpcb': ['C25905']},
                     resistance=5100, display_resistance='5.1kΩ')
        if t == 'source_port':
            key, _ = nets[n['name']]; n['subcircuit_connectivity_map_key'] = key
        out.append(n)
    d.extend(out)
    return {e['name']: e['source_port_id'] for e in out if e['type'] == 'source_port'}, \
           {e['source_port_id']: e for e in out if e['type'] == 'schematic_port'}

NH = {'pin1': (K_DVB, N_DVB), 'pin2': (K_DP, N_DP)}
NL = {'pin1': (K_DP, N_DP), 'pin2': (K_GND, N_GND)}
hp, hs = clone('R_USB_DET_H', (0, -10.0), (15.5, 7.4), NH)
lp, ls = clone('R_USB_DET_L', (0.9, -10.0), (15.5, 5.0), NL)
S1 = 'schematic_sheet_1'
for nm, ports, nets in (('R_USB_DET_H', hp, NH), ('R_USB_DET_L', lp, NL)):
    for pin, spid in ports.items():
        key, net = nets[pin]
        strace(f'source_trace_{nm.lower()}_{pin}', spid, net, key,
               f'.{nm} > .{pin} to net.{ {N_DVB:"DATA_VBUS",N_DP:"DATA_PRESENT",N_GND:"GND"}[net] }')
sh = {p: e for p, e in hs.items()}; sl = {p: e for p, e in ls.items()}
H1, H2 = (sh[hp['pin1']]['center'], sh[hp['pin2']]['center'])
L1, L2 = (sl[lp['pin1']]['center'], sl[lp['pin2']]['center'])
for e in list(sh.values()) + list(sl.values()): e['is_connected'] = True
schtrace('pro_trace_usbdet_vbus', S1, 'source_trace_r_usb_det_h_pin1', K_DVB, (H1['x'], H1['y']), (H1['x'], H1['y'] + 0.65), sh[hp['pin1']]['schematic_port_id'])
label('pro_net_usbdet_vbus', S1, N_DVB, K_DVB, 'DATA_VBUS', (H1['x'], H1['y'] + 0.65), 'bottom', 'rail_up')
d.append({'type': 'schematic_trace', 'schematic_trace_id': 'pro_trace_usbdet_mid', 'schematic_sheet_id': S1,
          'source_trace_id': 'source_trace_r_usb_det_h_pin2', 'subcircuit_connectivity_map_key': K_DP,
          'edges': [{'from': {'x': H2['x'], 'y': H2['y']}, 'to': {'x': L1['x'], 'y': L1['y']},
                     'from_schematic_port_id': sh[hp['pin2']]['schematic_port_id'], 'to_schematic_port_id': sl[lp['pin1']]['schematic_port_id']}],
          'junctions': []})
mid = (H2['x'], (H2['y'] + L1['y']) / 2)
d.append({'type': 'schematic_trace', 'schematic_trace_id': 'pro_trace_usbdet_lbl', 'schematic_sheet_id': S1,
          'source_trace_id': 'source_trace_r_usb_det_h_pin2', 'subcircuit_connectivity_map_key': K_DP,
          'edges': [{'from': {'x': mid[0], 'y': mid[1]}, 'to': {'x': mid[0] + 0.65, 'y': mid[1]}}],
          'junctions': [{'x': mid[0], 'y': mid[1]}]})
label('pro_net_usbdet_dp', S1, N_DP, K_DP, 'DATA_PRESENT', (mid[0] + 0.65, mid[1]), 'left')
schtrace('pro_trace_usbdet_gnd', S1, 'source_trace_r_usb_det_l_pin2', K_GND, (L2['x'], L2['y']), (L2['x'], L2['y'] - 0.65), sl[lp['pin2']]['schematic_port_id'])
label('pro_net_usbdet_gnd', S1, N_GND, K_GND, 'GND', (L2['x'], L2['y'] - 0.65), 'top', 'rail_down')
for i, (txt, y) in enumerate((('DATA USB detect', 9.6), ('5.1 kΩ / 5.1 kΩ from DATA_VBUS → GPIO23 (high = DATA cable plugged in)', 9.05))):
    d.append({'type': 'schematic_text', 'schematic_text_id': f'pro_text_usbdet_{i}', 'schematic_sheet_id': S1, 'text': txt,
              'position': {'x': 12.6, 'y': y}, 'rotation': 0, 'font_size': 0.23 if i == 0 else 0.21, 'anchor': 'left', 'color': '#17465b'})

# ---- GPIO23 = DATA_PRESENT
mcu = sc['U_MCU']['source_component_id']
g23 = next(e for e in d if e['type'] == 'source_port' and e['source_component_id'] == mcu and e['name'] == 'GPIO23')
g23['subcircuit_connectivity_map_key'] = K_DP
strace('source_trace_gpio23_dp', g23['source_port_id'], N_DP, K_DP, '.U_MCU > .GPIO23 to net.DATA_PRESENT')
gs = byid('schematic_port', 'source_port_id', g23['source_port_id']); gs['is_connected'] = True
c = gs['center']
schtrace('pro_trace_gpio23_dp', 'schematic_sheet_2', 'source_trace_gpio23_dp', K_DP, (c['x'], c['y']), (c['x'] - 0.65, c['y']), gs['schematic_port_id'])
label('pro_net_gpio23_dp', 'schematic_sheet_2', N_DP, K_DP, 'DATA_PRESENT', (c['x'] - 0.65, c['y']), 'right')

# ---- RGB common anode to 3V3
pos = next(e for e in d if e['type'] == 'source_port' and e['source_component_id'] == sc['D_STATUS']['source_component_id'] and e['name'] == '_POS')
pos['subcircuit_connectivity_map_key'] = K_3V3
st = byid('source_trace', 'source_trace_id', 'source_trace_285')
st.update(connected_source_net_ids=[N_3V3], subcircuit_connectivity_map_key=K_3V3, display_name='.D_STATUS > ._POS to net.V3V3')
for e in d:
    if e['type'] == 'schematic_trace' and e.get('source_trace_id') == 'source_trace_285': e['subcircuit_connectivity_map_key'] = K_3V3
lb = byid('schematic_net_label', 'schematic_net_label_id', 'pro_net_628')
lb.update(source_net_id=N_3V3, subcircuit_connectivity_map_key=K_3V3, text='V3V3')
# drop the two DATA_VBUS top-layer tracks that only fed the LED anode
d[:] = [e for e in d if not (e['type'] == 'pcb_trace' and e['pcb_trace_id'] in ('compact_routed_trace_477_k0', 'compact_routed_trace_519_k0'))]

# ---- LED resistors for a 3.3 V anode
for nm, r, mpn, lc, disp in (('R_STATUS_R', 470, '0402WGF4700TCE', 'C25117', '470Ω'),
                             ('R_STATUS_G', 100, '0402WGF1000TCE', 'C25076', '100Ω'),
                             ('R_STATUS_B', 100, '0402WGF1000TCE', 'C25076', '100Ω')):
    s = sc[nm]; s.update(resistance=r, manufacturer_part_number=mpn, supplier_part_numbers={'jlcpcb': [lc]}, display_resistance=disp)
    byid('schematic_component', 'source_component_id', s['source_component_id'])['symbol_display_value'] = disp
    cad = byid('cad_component', 'source_component_id', s['source_component_id'])
    for k in ('model_obj_url', 'model_step_url'): cad[k] = cad[k].replace('C11702', lc)

# ---- notes
for e in d:
    if e['type'] == 'schematic_text':
        if e['schematic_text_id'] == 'pro_text_559': e['text'] = 'Common anode on 3V3 (works from either USB)'
        if e['schematic_text_id'] == 'pro_text_735': e['text'] = '1 kΩ / 10 nF RC filters into the RP2040 ADC. Overcurrent and open-winding check, not stall detection.'
json.dump(d, open(sys.argv[2], 'w'))
print('ok')
