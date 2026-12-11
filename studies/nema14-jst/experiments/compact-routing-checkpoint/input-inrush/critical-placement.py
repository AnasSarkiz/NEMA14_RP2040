"""Place new power parts against fixed courts; prioritize zero overlap and short moves."""
import argparse
import json
import runpy
from pathlib import Path

import numpy as np
from shapely import box, intersects
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

parser=argparse.ArgumentParser(description=__doc__)
for name in ('control','trial','output'):
    parser.add_argument(name,type=Path)
args=parser.parse_args()
courts=runpy.run_path(str(Path(__file__).with_name('fit.py')))['courts']
source=json.loads(args.trial.read_bytes())
parts={e['source_component_id']:e['name'] for e in source if e['type']=='source_component'}
records={parts[e['source_component_id']]:e for e in source if e['type']=='pcb_component'}
original=courts(source)
fixed_names=set(courts(json.loads(args.control.read_bytes()))) & set(original)
adjustable=[n for n in original if n not in fixed_names and n not in ('U_DATA_GATE','Q_DATA_OE','C_DATA_GATE','R_DATA_OE','R_DATA_BASE','R_DATA_BASE_OFF','R_DATA_BLEED')]
obstacles=[Point(e['center']['x'],e['center']['y']).buffer(e['radius']) for e in source if e['type']=='pcb_keepout' and e['shape']=='circle']
pcb=Polygon([(p['x'],p['y']) for p in next(e['outline'] for e in source if e['type']=='pcb_board')])
occupied=dict(original)
# Silicon and clamp first. Never displace an original part to place a new passive.
placed={}
skipped=[]
for n in sorted(adjustable,key=lambda n:(n not in ("R_ILIM_VM","R_RAMP_VM","R_UV_H_PD_BOOT","R_UV_L_PD_BOOT"),-original[n].area,n)):
    g=original[n]; w=g.bounds[2]-g.bounds[0];h=g.bounds[3]-g.bounds[1]
    c=g.centroid
    axis=np.arange(-15.5,15.51,.15)
    xx,yy=np.meshgrid(np.r_[axis,c.x],np.r_[axis,c.y])
    rect=box(xx-w/2,yy-h/2,xx+w/2,yy+h/2)
    hard=unary_union([g for name,g in occupied.items() if name!=n]+obstacles)
    legal=pcb.covers(rect) & ~intersects(hard,rect) & (np.hypot(xx-c.x,yy-c.y)<=3)
    if not legal.any():
        skipped.append(n)
        continue
    k=np.where(legal,np.hypot(xx-c.x,yy-c.y),np.inf).argmin()
    center=records[n]['center']
    placed[n]=[round(float(center['x']+xx.flat[k]-c.x),6),round(float(center['y']+yy.flat[k]-c.y),6)]
    occupied[n]=rect.flat[k]
print('Placed',len(placed),'skipped',skipped)
args.output.write_text(json.dumps(placed,indent=2,sort_keys=True)+'\n')
