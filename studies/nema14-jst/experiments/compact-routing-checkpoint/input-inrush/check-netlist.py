"""Verify both power inputs and every retained terminal on a freshly emitted board."""
import argparse
import json
from pathlib import Path

def connections(board):
    parts = {e['source_component_id']: e['name'] for e in board if e['type']=='source_component'}
    nets = {e['subcircuit_connectivity_map_key']:e['name'] for e in board if e['type']=='source_net'}
    return {(parts[p['source_component_id']],p['name']):nets.get(p.get('subcircuit_connectivity_map_key'))
            for p in board if p['type']=='source_port'}

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('control',type=Path)
parser.add_argument('candidate',type=Path)
args = parser.parse_args()
old = connections(json.loads(args.control.read_bytes()))
board = json.loads(args.candidate.read_bytes())
new = connections(board)
changes = {
    ('R_DP','pin2'):'GATED_DP',('R_DM','pin2'):'GATED_DM',
    ('U_PD','PG'):'CH224_PG_N',
    ('U_DRV','VBB1'):'MOTOR_VM',('U_DRV','VBB2'):'MOTOR_VM',
    ('C_BULK','pin1'):'MOTOR_VM',('C_VM','pin1'):'MOTOR_VM',('C_VCP','pin2'):'MOTOR_VM',
    ('R_VM_H','pin1'):'MOTOR_VM',
}
removed = {pin for pin in old if pin[0] in {"D_PD","D_DATA"}}
assert len(removed)==4 and not (removed & new.keys())
for pin,net in old.items():
    if pin in removed: continue
    # Old supplier defines pin1=A, pin2=K. The KiCad SMF16A trial uses pin1=K.
    mapped = {('D_TVS','pin1'):('D_TVS','A'),('D_TVS','pin2'):('D_TVS','K')}.get(pin,pin)
    assert mapped in new and new[mapped]==changes.get(pin,net),(pin,net,new.get(mapped))
for stage,inp,out in [('LOGIC','DATA_VBUS','LOGIC_IN'),('PD_BOOT','PD_VBUS','LOGIC_IN'),('VM','PD_VBUS','MOTOR_VM')]:
    for pin,net in [('IN',inp),('OUT',out),('GND','GND'),('EN_UVLO','UV_'+stage),
                    ('OVLO','OV_'+stage),('ILM','ILIM_'+stage),('DVDT','RAMP_'+stage)]:
        assert new['U_LIMIT_'+stage,pin]==net,(stage,pin,net)
for key,net in {('D_VM_CLAMP','A'):'GND',('D_VM_CLAMP','K'):'MOTOR_VM',
                ('Q_PD_ACCEPT','pin2'):'PD_VBUS',('Q_PD_ACCEPT','pin1'):'PG_BASE',
                ('Q_PD_ACCEPT','pin3'):'PD_ACCEPTED',('Q_PD_STATUS','pin1'):'STATUS_BASE',
                ('Q_PD_STATUS','pin2'):'GND',('Q_PD_STATUS','pin3'):'PD_GOOD'}.items():
    assert new[key]==net,key
for pin,net in {'D1P':'GATED_DP','D1M':'GATED_DM','DM':'USB_DM','DP':'USB_DP','GND':'GND',
                'OE_N':'DATA_OE_N','SEL':'GND','VCC':'V3V3'}.items():
    assert new['U_DATA_GATE',pin]==net,pin
for key,net in {('U_PD','VBUS'):'PD_VBUS',('U_PD','VHV'):'PD_VHV',('U_ESD','VBUS'):'DATA_VBUS',
                ('R_DATA_BASE','pin1'):'DATA_VBUS',('Q_DATA_OE','pin3'):'DATA_OE_N',
                ('R_BOOT','pin1'):'QSPI_SS',('TP_BOOT','pin1'):'BOOT_PAD'}.items():
    assert new[key]==net,key
layers = {p['source_component_id']:p['layer'] for p in board if p['type']=='pcb_component'}
added = [p for p in board if p['type']=='source_component' and not any(k[0]==p['name'] for k in old)]
assert all(layers[p['source_component_id']]=='top' for p in added)
assert not any(p['type'] in ('pcb_trace','pcb_via','pcb_copper_pour') for p in board)
assert new['R_RAMP_VM','pin1']=='RAMP_VM' and new['C_RAMP_VM','pin1']=='RAMP_VM_RC'
print(f'{len(old)-len(removed)} retained pins compared, four legacy diode pins removed, {len(changes)} intentional changes, {len(added)} new top-side parts.')
