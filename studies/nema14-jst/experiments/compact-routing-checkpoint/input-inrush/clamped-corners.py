"""Exercise fallback, takeover and absent-PG fault with a clamp feed."""
from itertools import product
from pathlib import Path
import re
import subprocess
import tempfile

template=Path(__file__).with_name('clamped-handover.cir').read_text()
with tempfile.TemporaryDirectory() as directory:
    circuit=Path(directory)/'test.cir'
    for ramp,pg in product(('50u','350u','1m','10m'),(0,1)):
        results=[]
        for load,delay,clamp,source,data in product((.05,.30),('0','10u'),(5.25,6.2),(.05,.25),(0,5.25)):
            params=f'.param rise={ramp} sr={source} cap=12u load={load} clamp={clamp} delay={delay} data={data} pg={pg}'
            circuit.write_text(re.sub(r'^\.param .*$',params,template,flags=re.M).replace('.tran 1u 230m','.tran 10u 230m'))
            result=subprocess.run(['ngspice','-b',str(circuit)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,check=True)
            values={k:float(v) for k,v in re.findall(r'^(peak|minimum|endrail|plateau|energy)\s*=\s*([-+.\deE]+)',result.stdout,re.M)}
            assert len(values)==5, result.stdout[-1000:]
            results.append(values)
        print(ramp,pg,'peak A',round(max(-v['peak'] for v in results),3),
              'minimum logic V',round(min(v['minimum'] for v in results),3),
              'end W',round(max(v['plateau'] for v in results),3),
              'boot energy J',round(max(v['energy'] for v in results),3),flush=True)
