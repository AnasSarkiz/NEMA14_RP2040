import json
def schmove(d, comp, newc):
    sc = next(e for e in d if e['type'] == 'source_component' and e['name'] == comp)
    c = next(e for e in d if e['type'] == 'schematic_component' and e['source_component_id'] == sc['source_component_id'])
    dx, dy = newc[0] - c['center']['x'], newc[1] - c['center']['y']
    c['center'] = {'x': newc[0], 'y': newc[1]}
    ports = [e for e in d if e['type'] == 'schematic_port' and e.get('schematic_component_id') == c['schematic_component_id']]
    pid = {p['schematic_port_id'] for p in ports}
    for p in ports: p['center']['x'] += dx; p['center']['y'] += dy
    ends = []
    for t in d:
        if t['type'] == 'schematic_trace' and any(ed.get('from_schematic_port_id') in pid or ed.get('to_schematic_port_id') in pid for ed in t['edges']):
            if any(ed.get('to_schematic_port_id') for ed in t['edges']) and not all(ed.get('from_schematic_port_id', '') in pid or ed.get('to_schematic_port_id', '') in pid or True for ed in t['edges']): pass
            for ed in t['edges']:
                ends.append((round(ed['to']['x'], 6), round(ed['to']['y'], 6)))
                for k in ('from', 'to'): ed[k]['x'] += dx; ed[k]['y'] += dy
            for j in t.get('junctions', []): j['x'] += dx; j['y'] += dy
    for l in d:
        if l['type'] == 'schematic_net_label' and (round(l['anchor_position']['x'], 6), round(l['anchor_position']['y'], 6)) in ends:
            for k in ('anchor_position', 'center'): l[k]['x'] += dx; l[k]['y'] += dy
