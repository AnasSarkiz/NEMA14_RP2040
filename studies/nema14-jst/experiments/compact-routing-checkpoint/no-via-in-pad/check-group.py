"""Test concrete shunt and barrel translations against the frozen PCB and CAM openings."""
import argparse
import hashlib
import json
import runpy
import sys
from pathlib import Path

from shapely.affinity import rotate, translate
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('board', type=Path)
parser.add_argument('cam', type=Path)
args = parser.parse_args()
raw = args.board.read_bytes()
if hashlib.sha256(raw).hexdigest() != '0e7449863e5407740acb5a84fd46737a9efc3897e27a60d0160880d9a1b551dd':
    raise ValueError('Expected the released circuit')
board = json.loads(raw)
sys.path.insert(0,str(Path('scripts').resolve()))
shape = runpy.run_path('scripts/inspect-copper.py')['pad_shape']
artwork = runpy.run_path('experiments/compact-locality-routing/check-usb-bypass.py')['artwork']
mask = unary_union([artwork(args.cam / f'{side}_{layer}.gbr') for side in ('F','B') for layer in ('Mask','Paste')])
sources = {e['source_component_id']:e['name'] for e in board if e['type']=='source_component'}
names = {e['pcb_component_id']:sources[e['source_component_id']] for e in board if e['type']=='pcb_component'}
poses = {names[e['pcb_component_id']]:e for e in board if e['type']=='pcb_component'}
def polygon(outline):
    return Polygon([(p['x'],p['y']) for p in outline])
courts = {names[e['pcb_component_id']]:polygon(e['outline']) for e in board
          if e['type']=='pcb_courtyard_outline' and e['layer']=='top'}
def pad(ref, pin):
    return next(e for e in board if e['type']=='pcb_smtpad' and names[e['pcb_component_id']]==ref and pin in e['port_hints'])
ep = shape(pad('U_DRV','pin29'))
old = poses['R_SB']
origin = (old['center']['x'],old['center']['y'])
outline = polygon(next(e['outline'] for e in board if e['type']=='pcb_board'))
for x,y,angle,vx,vy in [(-11,-7.50,0,-7.014873,-9.029873),(-10.50,-12.25,270,-9.239873,-13.629873)]:
    def relocated(g):
        return translate(rotate(g, angle-old['rotation'],origin=origin),x-origin[0],y-origin[1])
    court = relocated(courts['R_SB'])
    via = Point(vx,vy)
    pin = relocated(shape(pad('R_SB','pin2'))).centroid
    collisions = sorted(n for n,g in courts.items() if n!='R_SB' and g.intersection(court).area>1e-8)
    assert outline.covers(via.buffer(.30+.25)) and outline.covers(court)
    mask_margin = via.distance(mask)-.30
    assert mask_margin>=.075
    print(f'Shunt ({x:.2f},{y:.2f}) {angle}°, barrel ({vx:.6f},{vy:.6f}), '
          f'optimistic length {via.distance(pin)+via.distance(ep):.3f} mm, '
          f'land to existing openings {mask_margin:.3f} mm, interfering courtyards {collisions}')
