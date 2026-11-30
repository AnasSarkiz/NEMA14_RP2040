"""Extend the independent reader to axis-aligned rectangles; Core is untouched.
The original circle check and thresholds remain byte-for-byte in the generated
function. New rectangle geometry is checked rather than skipped.
"""
from pathlib import Path
import sys,types
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'scripts'));p=R/'scripts/inspect-copper.py';src=p.read_text();needle="if e['shape']!='circle':raise ValueError('Unsupported keepout')\n    k=Point(e['center']['x'],e['center']['y']).buffer(e['radius'],quad_segs=P)";assert src.count(needle)==1
replacement="""if e['shape']=='circle':k=Point(e['center']['x'],e['center']['y']).buffer(e['radius'],quad_segs=P)
    elif e['shape']=='rect':
     if e.get('ccw_rotation',0)!=0:raise ValueError('Rotated rectangle keepout not supported')
     x,y=e['center']['x'],e['center']['y'];k=box(x-e['width']/2,y-e['height']/2,x+e['width']/2,y+e['height']/2)
    else:raise ValueError('Unsupported keepout')"""
copper=types.ModuleType('independent_rect_copper');copper.__file__=str(p);exec(compile(src.replace(needle,replacement),str(p),'exec'),copper.__dict__);pad=copper.pad_shape;copper.pad_shape=lambda e,drill=False:pad({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
