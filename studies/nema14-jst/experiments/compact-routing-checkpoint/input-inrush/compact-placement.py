"""Screen package and assembly changes against the released top courtyards."""
import argparse
import json
from pathlib import Path
import runpy

import numpy as np
from shapely import box, intersects
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

courts = runpy.run_path(str(Path(__file__).with_name("fit.py")))["courts"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("control", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    original = courts(json.loads(args.control.read_bytes()))
    board = json.loads(args.candidate.read_bytes())
    trial = courts(board)
    outline = next(e["outline"] for e in board if e["type"] == "pcb_board")
    pcb = Polygon([(p["x"], p["y"]) for p in outline])
    holes = [Point(e["center"]["x"], e["center"]["y"]).buffer(e["radius"])
             for e in board if e["type"] == "pcb_keepout" and e["shape"] == "circle"]
    fixed = (set(original) & set(trial)) - {"D_TVS"}
    free = pcb.difference(unary_union(holes + [trial[n] for n in fixed]))
    added = sum(g.area for n, g in trial.items() if n not in fixed)
    print(f"Available {free.area:.3f}, required {added:.3f} mm2")
    # Optimistic package-only bound. The buzzer recommended pads occupy 6 x 2.4
    # while its nominal body occupies 4 x 4. The reservoir uses bare nominal
    # body here: actual pads, tolerance, and assembly allowance can only add area.
    allowances = [("nominal rectangular envelopes", 6, 4, 7.3, 4.3),
                  ("0.25 mm assembly allowance", 6.5, 4.5, 7.8, 4.8)]
    reopened = {"BZ1", "C_BULK"}
    reopened_area = pcb.difference(unary_union(
        holes + [trial[n] for n in fixed - reopened])).area
    for label, bw, bh, cw, ch in allowances:
        print(f"{label}: remaining {reopened_area - added - bw*bh - cw*ch:.3f} mm2")
    # A tighter necessary condition: test whether there is a landing for both
    # large switches even before the other new components. Rectangular native
    # switch courts are centered on the scan points. Touching is rejected.
    lo, bot, hi, top = pcb.bounds
    ref = trial["U_LIMIT_VM"].bounds
    w, h = ref[2]-ref[0], ref[3]-ref[1]
    for removed in (set(), {"BZ1"}, {"C_BULK"}, reopened):
        obstacles = unary_union(holes + [trial[n] for n in fixed - removed])
        choices = []
        for width, height in ((w, h), (h, w)):
            xx, yy = np.meshgrid(np.arange(lo+width/2, hi-width/2, .10),
                                 np.arange(bot+height/2, top-height/2, .10))
            rects = box(xx-width/2, yy-height/2, xx+width/2, yy+height/2)
            ok = ~intersects(obstacles, rects) & pcb.buffer(-.25).covers(rects)
            for rect in rects[ok]:
                choices.append(rect)
        pair = None
        for first in choices:
            for second in choices:
                if not first.intersects(second):
                    pair = [tuple(round(v, 3) for v in g.bounds) for g in (first,second)]
                    break
            if pair: break
        print("Reopened", sorted(removed), "single poses", len(choices), "pair bounds", pair)


if __name__ == "__main__":
    main()
