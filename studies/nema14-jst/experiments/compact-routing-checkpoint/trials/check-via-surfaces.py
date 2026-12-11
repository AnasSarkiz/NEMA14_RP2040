"""Cross-check the through-via drill locations against both masks and stencils."""
import argparse
import hashlib
import json
import math
import runpy
from pathlib import Path

from gerbonara import ExcellonFile
from gerbonara.graphic_objects import Flash
from shapely.geometry import Point

artwork = runpy.run_path(str(Path(__file__).with_name("compare-ground.py")))["artwork"]


def verify(board, plots, checkpoint):
    contract = json.loads(checkpoint.read_bytes())
    source = board.read_bytes()
    if hashlib.sha256(source).hexdigest() != contract["board_sha256"]:
        raise ValueError("The surface check requires the exact native PCB")
    vias = [e for e in json.loads(source) if e["type"] == "pcb_via"]
    drills = [d for d in ExcellonFile.open(plots / "drill-L1-L4.drl").objects
              if isinstance(d, Flash) and abs(d.tool.diameter - 0.30) < 1e-6]
    if len(vias) != len(drills) or len(vias) != contract["via_count"]:
        raise ValueError("Native through vias and plotted 0.30 mm drills must match")
    holes = {}
    for via in vias:
        matches = [d for d in drills if math.dist((via["x"], via["y"]), (d.x, d.y)) < 0.00008]
        if len(matches) != 1:
            raise ValueError(f"{via['pcb_via_id']} matched {len(matches)} plotted through drills")
        match = matches[0]
        holes[via["pcb_via_id"]] = (Point(match.x, match.y), match.tool.diameter / 2)
    if len({point.wkb for point, _ in holes.values()}) != len(drills):
        raise ValueError("Multiple native vias match one plotted hole")

    for side, prefix in (("top", "F"), ("bottom", "B")):
        for kind, expected in (("Mask", "exposed_bores"), ("Paste", "paste_exposed_bores")):
            geometry = artwork(plots / f"{prefix}_{kind}.gbr")
            gaps = {name: center.distance(geometry) - radius for name, (center, radius) in holes.items()
                    if not geometry.is_empty}
            exposed = {name for name, gap in gaps.items() if gap < 0}
            if exposed != set(contract[expected][side]):
                raise ValueError(f"{side} {kind} drill intersections changed: {sorted(exposed)}")
            for name, minimum in contract["signal_bore_minimum_surface_gap_mm"].items():
                if name not in holes or gaps.get(name, math.inf) < minimum:
                    raise ValueError(f"{name} lost its reviewed gap to {side} {kind}")
            print(f"{side} {kind}: {len(exposed)} exposed through-via bores")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("board", "plots", "checkpoint"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    verify(args.board, args.plots, args.checkpoint)
