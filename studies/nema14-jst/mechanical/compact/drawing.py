"""Bind the reviewed WAGO drawing coordinates to the compact native circuit by reference, pin and net."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / 'src/compact/drawing.json'
WAGO_BLOB = '260e45abd917e1b8f193845ebe09d6bf29c17904'

def read(path):
    return json.loads(path.read_bytes())

def bindings(records, wago=False):
    def table(kind):
        return {r[kind+'_id']:r for r in records if r['type']==kind}
    components={i:e['name'] for i,e in table('source_component').items()}
    nets={i:e['name'] for i,e in table('source_net').items()}
    ports={}
    for i,p in table('source_port').items():
        ref=components[p['source_component_id']]
        pin=p['name']
        if wago and ref in ('J_PD','J_DATA'):
            # Normalize split WAGO lands to the new receptacle's paired physical contacts.
            pin={'VBUS1':'VBUS2','VBUS2':'VBUS1','VBUS3':'VBUS2','VBUS4':'VBUS1',
                 'GND3':'GND1','GND4':'GND2'}.get(pin,pin)
        ports[i]=ref+'.'+pin
    traces={i:'|'.join([','.join(sorted(ports[v] for v in t['connected_source_port_ids'])),
                         ','.join(sorted(nets[v] for v in t['connected_source_net_ids']))])
            for i,t in table('source_trace').items()}
    return {'source_component_id':components,'source_port_id':ports,'source_trace_id':traces,
            'source_net_id':nets,'source_group_id':{i:e.get('name','') for i,e in table('source_group').items()},
            'subcircuit_connectivity_map_key':{e['subcircuit_connectivity_map_key']:e['name'] for e in table('source_net').values()}}

def remap(e,maps):
    return {k:maps[k][v] if k in maps else v for k,v in e.items()}

def import_layout(path):
    data=path.read_bytes()
    assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==WAGO_BLOB
    frozen=json.loads(data)
    lookup=bindings(frozen,wago=True)
    src={e['source_port_id']:e for e in frozen if e['type']=='source_port'}
    rendered=[]
    for old in frozen:
        if not old['type'].startswith('schematic_'):continue
        e=remap(old,lookup)
        if e['type']=='schematic_component' and e['source_component_id'] in ('J_DATA','J_PD'):
            # Preserve the existing wire attachment positions and change physical pin identities.
            oldref=old['source_component_id']
            by_number={p['pin_number']:lookup['source_port_id'][pid] for pid,p in src.items() if p['source_component_id']==oldref}
            for side in e['port_arrangement'].values():side['pins']=[by_number[k] for k in side['pins']]
            del e['port_labels']
        if e['type']=='schematic_text':
            corrections={'NEMA14 / RP2040 V2':'NEMA14 JST',
                '34.5 × 34.5 mm  |  4-layer PCB  |  Prototype: use hash-bound V2 order package':'31.4 × 31.4 mm four-layer PCB inside a 35 mm case. Development routing.',
                'USB4145-03-0070-C':'TYPE-C-31-M-12',
                '250-204':'SM04B-SRSS-TB',
                'WAGO 250-204: 1 A+ / 2 A− / 3 B+ / 4 B−':'JST SH motor pins   1 A+ black / 2 A− green / 3 B+ red / 4 B− blue',
                'AS5600 optional on bottom; 100 nF and 1 µF supply capacitors fitted on top':'Optional bottom AS5600 and its two top supply capacitors are DNP.',
                'U_ENCODER: bottom / DO NOT PLACE. Both supply capacitors: top / FITTED.':'U_ENCODER, C_ENCODER and C_ENCODER_BULK are all DNP.',
                'V2 ENGINEERING DRAFT — placement, routing, terminal wire fit and CAM not yet qualified.':'NEMA14 JST development drawing. Routing, cable fit and CAM require verification.'}
            e['text']=corrections.get(e['text'],e['text']).replace('Rev V2 prototype','NEMA14 JST')
        rendered.append(e)
    TEMPLATE.write_text(json.dumps(rendered,separators=(',',':'),ensure_ascii=False)+'\n')

def apply(board_path):
    board=read(board_path)
    assert not any(e['type'].startswith('schematic_') for e in board),'Expected a fresh native PCB build'
    lookup=bindings(board)
    reverse={k:{v:i for i,v in m.items()} for k,m in lookup.items()}
    ports={lookup['source_port_id'][p['source_port_id']]:p for p in board if p['type']=='source_port'}
    drawing=[]
    for base in read(TEMPLATE):
        e=remap(base,reverse)
        if e['type']=='schematic_component' and base['source_component_id'] in ('J_DATA','J_PD'):
            labels={}
            for side in e['port_arrangement'].values():
                ps=[ports[name] for name in side['pins']]
                side['pins']=[p['pin_number'] for p in ps]
                labels.update({'pin'+str(p['pin_number']):p['name'] for p in ps})
            e['port_labels']=labels
        if e['type']=='schematic_port':
            p=ports[base['source_port_id']]
            e['pin_number']=p['pin_number']
            e['is_connected']=bool(p.get('subcircuit_connectivity_map_key'))
            if base['source_port_id'].split('.')[0] in ('J_DATA','J_PD'):e['display_pin_label']=p['name']
        drawing.append(e)
    board_path.write_text(json.dumps(board+drawing,separators=(',',':'),ensure_ascii=False))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('board',type=Path)
    parser.add_argument('--import-wago',type=Path,help='Regenerate the layout from the pinned WAGO index.circuit.json')
    args=parser.parse_args()
    if args.import_wago:import_layout(args.import_wago)
    apply(args.board)
