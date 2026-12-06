"""Compare installed part identities and physical-pin functions to the frozen NEMA14 WAGO BOM."""
import argparse
import hashlib
import json
import re
import math
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASELINE = HERE / 'wago-components.json'
WAGO_BLOB = '260e45abd917e1b8f193845ebe09d6bf29c17904'
ALTERNATES = {
    'J_DATA': ('TYPE-C-31-M-12', 'C165948'),
    'J_PD': ('TYPE-C-31-M-12', 'C165948'),
    'J_MOTOR': ('SM04B-SRSS-TB(LF)(SN)', 'C160404'),
}
def inventory(board):
    """Split composite USB lands into their separately named mating contacts."""
    def rows(kind):return [e for e in board if e['type']==kind]
    result={}
    nets={e['subcircuit_connectivity_map_key']:e['name'] for e in rows('source_net')}
    owners={e['source_component_id']:e['name'] for e in rows('source_component')}
    population={owners[e['source_component_id']]:e.get('do_not_place',False) for e in rows('pcb_component')}
    for e in rows('source_component'):
        name=e['name']
        assert name not in result
        result[name]={k:e[k] for k in ('manufacturer_part_number','supplier_part_numbers','resistance','capacitance','inductance','max_voltage_rating','channel_type','mosfet_mode') if k in e}
        result[name].update(dnp=population[name],pins={})
    for p in rows('source_port'):
        name=owners[p['source_component_id']]
        key=p.get('subcircuit_connectivity_map_key')
        net=nets[key] if key else None
        if name in ('J_DATA','J_PD'):
            if p['name'].startswith('EH'):labels=[p['name']]
            else:
                contacts=next(h for h in p['port_hints'] if re.fullmatch(r'(?:[AB]\d+)+',h))
                labels=re.findall(r'[AB]\d+',contacts)
        elif name=='J_MOTOR' and p['name'] in ('MOUNT1','MOUNT2'):
            assert net is None
            continue
        else:labels=[str(p['pin_number'])]
        for label in labels:
            assert label not in result[name]['pins'],(name,label)
            result[name]['pins'][label]=net
    return result

def check_sheet_symbols(board):
    sources = {e['source_component_id']: e['name'] for e in board if e['type'] == 'source_component'}
    sheets = {e['schematic_sheet_id'] for e in board if e['type'] == 'schematic_sheet'}
    symbols = [e for e in board if e['type'] == 'schematic_component']
    assigned = [e['source_component_id'] for e in symbols]
    if Counter(assigned) != Counter(sources.keys()):
        raise ValueError('Every source component must appear exactly once on the schematic')

    boxes = defaultdict(list)
    for symbol in symbols:
        sheet = symbol['schematic_sheet_id']
        if sheet not in sheets:
            raise ValueError(f"Unassigned sheet for {sources[symbol['source_component_id']]}")
        angle = math.radians(symbol.get('rotation', 0))
        x_axis = (math.cos(angle), math.sin(angle))
        y_axis = (-x_axis[1], x_axis[0])
        center, size = symbol['center'], symbol['size']
        corners = [(center['x'] + dx*x_axis[0] + dy*y_axis[0], center['y'] + dx*x_axis[1] + dy*y_axis[1])
                   for dx in (-size['width']/2, size['width']/2) for dy in (-size['height']/2, size['height']/2)]
        boxes[sheet].append((sources[symbol['source_component_id']], corners, (x_axis, y_axis)))

    def extent(corners, axis):
        values = [x*axis[0] + y*axis[1] for x, y in corners]
        return min(values), max(values)

    for sheet, entries in boxes.items():
        for (name_a, a, axes_a), (name_b, b, axes_b) in combinations(entries, 2):
            for axis in (*axes_a, *axes_b):
                low_a, high_a = extent(a, axis)
                low_b, high_b = extent(b, axis)
                if min(high_a, high_b) - max(low_a, low_b) <= 1e-9:
                    break
            else:
                raise ValueError(f'{name_a} and {name_b} overlap on {sheet}')
    print(f'{len(symbols)} schematic component boxes on {len(boxes)} sheets have no positive-area overlap.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--freeze',type=Path,help='Regenerate the reference from the exact WAGO index.circuit.json')
    args=parser.parse_args()
    if args.freeze:
        data=args.freeze.read_bytes()
        assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==WAGO_BLOB
        reference=inventory(json.loads(data))
        BASELINE.write_text('{\n'+',\n'.join('  '+json.dumps(n)+': '+json.dumps(reference[n],sort_keys=True) for n in sorted(reference))+'\n}\n')
    expected=json.loads(BASELINE.read_text())
    board=json.loads((HERE/'board.circuit.json').read_text())
    actual=inventory(board)
    check_sheet_symbols(board)
    assert len(expected)==106 and set(actual)==set(expected),set(expected)^set(actual)
    for name,(mpn,lcsc) in ALTERNATES.items():
        expected[name].update(manufacturer_part_number=mpn,supplier_part_numbers={'jlcpcb':[lcsc]})
    for name in ('C_ENCODER','C_ENCODER_BULK'):expected[name]['dnp']=True
    for name in expected:assert actual[name]==expected[name],(name,actual[name],expected[name])
    print('106 WAGO references, physical mating contacts and all other numbered pins match. Three connector substitutions and two encoder capacitor DNP changes verified.')
