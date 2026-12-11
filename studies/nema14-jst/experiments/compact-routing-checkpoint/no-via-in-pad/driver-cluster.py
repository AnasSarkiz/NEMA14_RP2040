"""Rigid driver/shunts/bypasses placement screen. Copper is excluded."""
import argparse
import json
import runpy
from pathlib import Path

import numpy as np
from shapely import box, intersects
from shapely.affinity import rotate
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    board = json.loads(parser.parse_args().board.read_bytes())
    source = Path(__file__).resolve().parents[1] / "input-inrush" / "fit.py"
    courts = runpy.run_path(str(source))["courts"](board)
    group = {"U_DRV", "R_SA", "R_SB", "C_VM", "C_CP", "C_VCP", "C_VREG"}
    origin = courts["U_DRV"].centroid.coords[0]
    outline = next(e["outline"] for e in board if e["type"] == "pcb_board")
    pcb = Polygon([(p["x"], p["y"]) for p in outline])
    # The compact board is rectangular; all screened courts have orthogonal edges.
    assert pcb.equals(pcb.envelope)
    assert all(abs(courts[n].area - courts[n].envelope.area) < 1e-6 for n in group)
    keepouts = [Point(e["center"]["x"],e["center"]["y"]).buffer(e["radius"])
                for e in board if e["type"] == "pcb_keepout" and e["shape"] == "circle"]
    # A 1 mm translation or a 90 degree reorientation is a distinct breakout.
    axis = np.arange(-31,31.01,.25)
    dx,dy = np.meshgrid(axis,axis)
    small_neighbors = [n for n,g in courts.items() if n not in group|{"BZ1","C_BULK"}
                       and g.distance(courts["U_DRV"]) < 4 and g.area < 15]
    single_reopens = [{"BZ1","C_BULK",n} for n in sorted(small_neighbors)]
    print("Third-neighbor tests:", sorted(small_neighbors))
    for removed in [set(), {"BZ1","C_BULK"}, *single_reopens]:
        hard = unary_union(keepouts + [g for n,g in courts.items() if n not in group|removed])
        for angle in (0,90,180,270):
            valid = (np.hypot(dx,dy) >= 1.) if angle == 0 else np.ones(dx.shape,bool)
            for name in sorted(group):
                x0,y0,x1,y1 = rotate(courts[name],angle,origin=origin).bounds
                allowed = ((x0+dx >= pcb.bounds[0]) & (y0+dy >= pcb.bounds[1]) &
                           (x1+dx <= pcb.bounds[2]) & (y1+dy <= pcb.bounds[3]))
                valid &= allowed
                rows,cols = np.where(valid)
                rects = box(x0+dx[valid], y0+dy[valid], x1+dx[valid], y1+dy[valid])
                valid[rows,cols] = ~intersects(hard,rects)
            motions = np.hypot(dx,dy)
            best = np.where(valid,motions,np.inf).argmin()
            if len(removed) > 2 and not valid.any():
                continue
            print(sorted(removed),angle,int(valid.sum()),
                  (dx.flat[best],dy.flat[best]) if valid.any() else None)


if __name__ == "__main__":
    main()
