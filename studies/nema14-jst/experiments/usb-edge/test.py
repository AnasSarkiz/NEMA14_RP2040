"""Regenerate placement and prove its rejection without modifying the accepted board."""
from pathlib import Path
import json,subprocess,tempfile,gzip,os,copy,hashlib
root=Path(__file__).resolve().parents[2]
def load(p):return json.loads(p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes()))
def records(j,t):
 a=copy.deepcopy([e for e in j if e['type']==t])
 for e in a:
  e.pop('model_obj_url',None);e.pop('model_step_url',None)
 return a
print('Checking compressed source manifests and exact JST envelope hash',flush=True)
manifest=load(root/'artifacts/iteration-15/manifest.json')
for name,row in manifest.items():
 z=(root/'artifacts/iteration-15'/row['gzip_file']).read_bytes();raw=gzip.decompress(z)
 assert hashlib.sha256(z).hexdigest()==row['gzip_sha256'] and hashlib.sha256(raw).hexdigest()==row['sha256'],name
assert load(root/'artifacts/iteration-15/jst-plug.json')['board_sha256']==manifest['datum.circuit.json']['sha256']
subprocess.run([os.environ.get('PYTHON','python3'),'experiments/usb-edge/audit.py'],cwd=root,check=True,stdout=subprocess.DEVNULL,timeout=75)
with tempfile.TemporaryDirectory(prefix='nema14-jst-usb-') as tmp:
 out=Path(tmp);env={**os.environ,'NEMA14_USB_ARTIFACTS':tmp}
 print('Regenerating four placement controls',flush=True)
 subprocess.run(['bun','experiments/usb-edge/render.ts'],cwd=root,env=env,check=True,stdout=subprocess.DEVNULL,timeout=75)
 print('Independent edge/collision audit',flush=True)
 subprocess.run([os.environ.get('PYTHON','python3'),'experiments/usb-edge/audit.py'],cwd=root,env=env,check=True,stdout=subprocess.DEVNULL,timeout=75)
 subprocess.run(['bun','experiments/usb-edge/test.ts'],cwd=root,env=env,check=True)
 for mode in ['baseline','flush','outward049','datum']:
  fresh=load(out/(mode+'.circuit.json'));gold=load(root/'artifacts/iteration-15'/(mode+'.circuit.json'))
  for t in ['source_component','source_port','source_trace','source_net','pcb_component','pcb_port','pcb_smtpad','pcb_plated_hole','pcb_board','pcb_hole','pcb_keepout','pcb_courtyard_outline','cad_component']:assert records(fresh,t)==records(gold,t),(mode,t)
 # Native CLI must reject rather than hide the recorded placement issues. No ignore-* options.
 print('Native CLI rejection check',flush=True)
 command=[str(root/'node_modules/.bin/tsci'),'build','experiments/usb-edge/candidate.tsx','--routing-disabled','--disable-parts-engine']
 r=subprocess.run(command,cwd=root,env={**env,'XDG_CONFIG_HOME':str(root/'.config')},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=90)
 assert r.returncode==1,r.stdout
 cli=load(root/'experiments/usb-edge/dist/candidate/circuit.json');fresh=load(out/'datum.circuit.json')
 for t in ['pcb_component','pcb_port','pcb_smtpad','pcb_plated_hole','pcb_board','pcb_hole','pcb_keepout','pcb_courtyard_outline','cad_component']:assert records(cli,t)==records(fresh,t),('native-CLI',t)
 assert len([e for e in cli if 'error' in e['type']])==20
 assert len([e for e in cli if e['type']=='pcb_component_outside_board_error'])==2
print('PASS: exact regenerated physical/source records for four controls; native CLI exit1 with20 placement errors preserved; accepted source untouched.')
