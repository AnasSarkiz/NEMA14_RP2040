"""Run unchanged existing process screen, supporting absolute native polygon pads.
Only absent polygon-origin defaults are supplied; no dimensions/rules are changed.
"""
from pathlib import Path
import sys
p=Path('experiments/placement/screen-process.py');s=p.read_text();old='s.loader.exec_module(g)';assert s.count(old)==1
s=s.replace(old,old+";_pad=g.pad_shape;g.pad_shape=lambda e,drill=False:_pad({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)")
sys.argv=[str(p),'artifacts/iteration-18/buzzer-routed.circuit.json','artifacts/iteration-18/buzzer-process-screen.json'];exec(compile(s,str(p),'exec'))
