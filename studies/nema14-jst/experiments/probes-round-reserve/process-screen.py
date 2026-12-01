"""Unchanged named process assumptions applied to the separate probe experiment."""
from pathlib import Path
import sys
p=Path('experiments/placement/screen-process.py');s=p.read_text();old='s.loader.exec_module(g)';assert s.count(old)==1;s=s.replace(old,old+";import importlib.util as _iu;_rs=_iu.spec_from_file_location('rect','experiments/probes-round-reserve/rect-geometry.py');_rm=_iu.module_from_spec(_rs);_rs.loader.exec_module(_rm);g=_rm.copper");sys.argv=[str(p),'artifacts/iteration-24/candidate.circuit.json','artifacts/iteration-24/process-screen.json'];exec(compile(s,str(p),'exec'))
