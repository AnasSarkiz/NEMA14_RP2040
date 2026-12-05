"""Compare installed part identities and physical-pin functions to the frozen NEMA14 WAGO BOM."""
import argparse
import hashlib
import json
import re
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
    actual=inventory(json.loads((HERE/'board.circuit.json').read_text()))
    assert len(expected)==106 and set(actual)==set(expected),set(expected)^set(actual)
    for name,(mpn,lcsc) in ALTERNATES.items():
        expected[name].update(manufacturer_part_number=mpn,supplier_part_numbers={'jlcpcb':[lcsc]})
    for name in ('C_ENCODER','C_ENCODER_BULK'):expected[name]['dnp']=True
    for name in expected:assert actual[name]==expected[name],(name,actual[name],expected[name])
    print('106 WAGO references, physical mating contacts and all other numbered pins match. Three connector substitutions and two encoder capacitor DNP changes verified.')
