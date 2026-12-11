"""Screen the native top courtyards of both switches. Run with candidate Circuit JSON."""
import argparse
import json
from pathlib import Path

import numpy as np

from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union


def courts(board):
    sources = {e['source_component_id']: e['name'] for e in board if e['type'] == 'source_component'}
    parts = {e['pcb_component_id']: sources[e['source_component_id']] for e in board if e['type'] == 'pcb_component'}
    result = {}
    for item in board:
        if item.get('layer') != 'top':
            continue
        if item['type'] == 'pcb_courtyard_outline':
            polygon = Polygon([(p['x'], p['y']) for p in item['outline']])
        elif item['type'] == 'pcb_courtyard_rect':
            x, y = item['center']['x'], item['center']['y']
            dx, dy = item['width'] / 2, item['height'] / 2
            polygon = box(x-dx, y-dy, x+dx, y+dy)
        else:
            continue
        result[parts[item['pcb_component_id']]] = polygon
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('control', type=Path)
    parser.add_argument('candidate', type=Path)
    args = parser.parse_args()
    control = courts(json.loads(args.control.read_bytes()))
    board = json.loads(args.candidate.read_bytes())
    candidate = courts(board)
    fixed = (set(control) & set(candidate)) - {'D_TVS'}
    keepouts = [Point(p['center']['x'], p['center']['y']).buffer(p['radius'])
                for p in board if p['type'] == 'pcb_keepout' and p['shape'] == 'circle']
    outline = next(e['outline'] for e in board if e['type'] == 'pcb_board')
    pcb = Polygon([(p['x'],p['y']) for p in outline])
    obstacles = unary_union([candidate[n] for n in fixed] + keepouts)
    print(f'Unoccupied top area {pcb.difference(obstacles).area:.3f} mm2')
    print(f'Proposed and replacement courtyards {sum(g.area for n,g in candidate.items() if n not in fixed):.3f} mm2')
    # Rectangular switch courtyard is translated without changing the footprint.
    # Test exact polygon intersection at every center, without raster inflation.
    from shapely import box as boxes, intersects, prepare
    step = .10
    prepare(obstacles)
    x0,y0,x1,y1 = pcb.bounds
    left, bottom, right, top = candidate['U_LIMIT_VM'].bounds
    width,height = right-left,top-bottom
    for w,h in [(width,height),(height,width)]:
        xx, yy = np.meshgrid(np.arange(x0+w/2,x1-w/2,step), np.arange(y0+h/2,y1-h/2,step))
        rect = boxes(xx-w/2, yy-h/2, xx+w/2, yy+h/2)
        valid = ~intersects(obstacles,rect)
        print(f'{w:.3f} x {h:.3f} mm: {valid.sum()} of {valid.size} placements clear')
        # Retain fixed headers, mounting, bridge and connectors. Count all other
        # released courtyards a proposed landing would force us to reopen.
        locked = ['J_PD','J_DATA','J_MOTOR','U_DRV','U_MCU']
        hard = unary_union(keepouts + [candidate[n] for n in locked if n in fixed])
        cost = np.zeros(xx.shape,dtype=int)
        for name in sorted(fixed - set(locked)):
            cost += intersects(candidate[name],rect)
        cost[intersects(hard,rect)] = len(fixed)+1
        best = cost.min()
        preferred = np.hypot(xx+9,yy+7)
        j,i = np.unravel_index(np.where(cost==best,preferred,np.inf).argmin(),cost.shape)
        moved = sorted(n for n in fixed if candidate[n].intersects(rect[j,i]))
        print(f'Closest minimum-displacement VM courtyard center ({xx[j,i]:.3f},{yy[j,i]:.3f}): {moved}')


if __name__ == '__main__':
    main()
