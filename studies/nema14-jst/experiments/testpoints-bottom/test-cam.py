"""Native bare-probe paste regression plus independent Gerber readback."""
from pathlib import Path
import subprocess,sys,json,gzip,importlib.util,os
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-20'
def run(a):subprocess.run(a,cwd=R,check=True,stdout=subprocess.DEVNULL,timeout=120)
for mode in ['before','candidate']:run(['bun','experiments/testpoints-bottom/cam-render.ts',mode])
old=json.loads(gzip.decompress((R/'artifacts/iteration-19/candidate.circuit.json.gz').read_bytes()));before=json.load(open(A/'before.circuit.json'));new=json.load(open(A/'candidate.circuit.json'))
s=importlib.util.spec_from_file_location('eq',R/'experiments/usb-zones/diagnose-equality.py');eq=importlib.util.module_from_spec(s);s.loader.exec_module(eq)
for typ in ['source_component','source_port','source_net','source_trace','pcb_board','pcb_component','pcb_port','pcb_smtpad','pcb_hole','pcb_plated_hole','pcb_courtyard_outline','pcb_keepout','pcb_trace','pcb_via','cad_component','pcb_silkscreen_path','pcb_silkscreen_text','pcb_solder_paste']:
 def records(j):return [{k:v for k,v in e.items() if k not in ['model_obj_url','model_step_url']} for e in j if e['type']==typ]
 eq.assert_records(records(old),records(before),typ)
run(['bun','experiments/testpoints-bottom/cam.ts']);run([sys.executable,'experiments/testpoints-bottom/cam-audit.py'])
cli=json.load(open(R/'experiments/testpoints-bottom/dist/index/circuit.json'))
eq.assert_records([e for e in new if e['type']=='pcb_solder_paste'],[e for e in cli if e['type']=='pcb_solder_paste'],'API/defaultCLI paste')
print('PASS: frozen7a control reproduced; exactly7 probe paste apertures removed. Cu/mask and unrelated8 bottom apertures preserved in native and actual Gerber readback. No routing/fab acceptance.')
