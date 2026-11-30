"""Separate conservative reserve-export comparison; not accepted board source."""
from pathlib import Path
import subprocess,sys,os,json
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-24';A.mkdir(exist_ok=True)
def run(args):subprocess.run(args,cwd=R,check=True,stdout=subprocess.DEVNULL,timeout=200)
run(['bun','experiments/bottom-brand/render.ts'])
run([sys.executable,'experiments/probes-complete/body-domains.py'])
run(['bun','experiments/probes-round-reserve/render.ts','original'])
run(['bun','experiments/probes-round-reserve/render.ts'])
for name in ['coverage','process-screen','audit-seven','critical','site-audit']:
 run([sys.executable,'experiments/probes-round-reserve/'+name+'.py'])
entry=subprocess.run([str(R/'node_modules/.bin/tsci'),'build','--routing-disabled','--disable-parts-engine'],cwd=R/'experiments/probes-round-reserve',env={**os.environ,'XDG_CONFIG_HOME':str(R/'.config')},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=200)
(A/'default-entry-cli.log').write_text(entry.stdout)
assert entry.returncode==1 and 'Build complete' in entry.stdout,entry.stdout
run([sys.executable,'experiments/probes-round-reserve/verify-seven-cli.py'])
run(['bun','experiments/probes-round-reserve/cam.ts'])
run([sys.executable,'experiments/probes-round-reserve/cam-audit.py'])
x=json.load(open(A/'seven-probe-summary.json'));assert x['shorts_spacing_open_nets']==[0,1,58] and len(x['verified_probe_connections'])==7
print('PASS separate native reserve representation comparison: seven physical probe ties,52traces/29vias,0short/1inherited spacing/58open nets. Full original screw circle conservatively covered; original4circle native control retains2keepout errors. Placement,original copper,pad/mask/paste/badge unchanged. Requires representation review; no board/process acceptance.')
