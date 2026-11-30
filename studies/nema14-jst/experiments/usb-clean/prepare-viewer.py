"""Prepare the exact native Circuit JSON for the native viewer, embedding only SHA-pinned OBJ URLs."""
from pathlib import Path
import json,gzip,base64,hashlib
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-16';src=A/'routed-control.circuit.json';raw=src.read_bytes() if src.exists() else gzip.decompress(Path(str(src)+'.gz').read_bytes());j=json.loads(raw);catalog=json.load(open(R/'src/jlcpcb-catalog.json'));names={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};hashes={}
for e in j:
 if e['type']!='cad_component' or not e.get('model_obj_url'):continue
 n=names[e['source_component_id']];part=catalog['parts']['C165948' if n in ['J_PD','J_DATA'] else catalog['components'][n]];p=(R/next(s for s in part['modelFiles'] if s.endswith('.obj'))).resolve();body=p.read_bytes();sha=hashlib.sha256(body).hexdigest();assert sha==part['sha256']['obj'],n;hashes[str(p.relative_to(R.parents[1]))]=sha;e['model_obj_url']='data:text/plain;base64,'+base64.b64encode(body).decode()
view=Path('/tmp/nema14-jst-viewer-exact');view.mkdir(exist_ok=True);(view/'package.json').write_text('{"name":"nema14-jst-tested-viewer","private":true,"main":"board.circuit.json"}\n');out=view/'board.circuit.json';staged=view/'board.circuit.json.new';staged.write_text(json.dumps(j,separators=(',',':')));staged.replace(out)
original=json.loads(raw);a=[{k:v for k,v in e.items() if k!='model_obj_url'} for e in original];z=[{k:v for k,v in e.items() if k!='model_obj_url'} for e in j];assert a==z
(A/'viewer-source.json').write_text(json.dumps({'tested_source_sha256':hashlib.sha256(raw).hexdigest(),'viewer_input_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'native_records_changed_only_model_obj_URLs':True,'embedded_obj_asset_sha256':hashes,'viewer':'pinned @tscircuit/cli native dev viewer; same CAD transforms and retained copper','encoder_do_not_place':next(e['do_not_place'] for e in j if e['type']=='pcb_component' and names.get(e.get('source_component_id'))=='U_ENCODER')},indent=2)+'\n')
print('Exact native records preserved; pinned supplier OBJ bytes embedded for the native viewer')
