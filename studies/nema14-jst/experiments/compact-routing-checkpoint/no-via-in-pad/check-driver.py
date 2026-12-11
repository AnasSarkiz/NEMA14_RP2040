"""Measure full-width top copper access from the A4988 EP with its own lands fixed.

Run from the study root. A single connected escape is screened at a time.
All foreign copper outside the package is removed for this optimistic bound.
"""
import argparse
import hashlib
import json
import runpy
import sys
from pathlib import Path

from shapely.geometry import Point
from shapely.ops import unary_union

parser = argparse.ArgumentParser()
parser.add_argument("board", type=Path)
parser.add_argument("--svg", type=Path)
args = parser.parse_args()
raw = args.board.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "0e7449863e5407740acb5a84fd46737a9efc3897e27a60d0160880d9a1b551dd"
board = json.loads(raw)
sys.path.insert(0, str(Path("scripts").resolve()))
pad_shape = runpy.run_path("scripts/inspect-copper.py")["pad_shape"]
driver = next(e["source_component_id"] for e in board if e.get("name") == "U_DRV")
component = next(e["pcb_component_id"] for e in board
                 if e["type"] == "pcb_component" and e["source_component_id"] == driver)
pins = {e["pcb_port_id"]: e["source_port_id"] for e in board if e["type"] == "pcb_port"}
ports = {e["source_port_id"]: e for e in board if e["type"] == "source_port"}
ground = next(e["subcircuit_connectivity_map_key"] for e in board if e.get("name") == "GND" and e["type"] == "source_net")
lands = [(pad_shape(e), ports.get(pins.get(e.get("pcb_port_id")), {}))
         for e in board if e["type"] == "pcb_smtpad" and e["pcb_component_id"] == component]
ep = next(g for g, p in lands if p.get("name") == "EP")
foreign = unary_union([g for g, p in lands if p.get("subcircuit_connectivity_map_key") != ground])
window = ep.buffer(5)
clearance = next(e["min_trace_to_pad_edge_clearance"] for e in board if e["type"] == "pcb_board")


def reachable(width):
    unavailable = foreign.buffer(clearance + width / 2, quad_segs=128)
    free = window.difference(unavailable)
    return next(g for g in getattr(free, "geoms", [free]) if g.covers(ep.centroid))


lo, hi = 0.40, 0.45
assert reachable(lo).intersects(window.boundary) and not reachable(hi).intersects(window.boundary)
for _ in range(18):
    middle = (lo + hi) / 2
    if reachable(middle).intersects(window.boundary):
        lo = middle
    else:
        hi = middle
domain = reachable(0.60)
radius = 0.30
assert domain.difference(ep.buffer(radius, quad_segs=128)).is_empty
outermost = max(Point(x, y).distance(ep) for x, y in domain.exterior.coords)
print(f"Maximum single full-width escape {lo:.6f}–{hi:.6f} mm")
print(f"At 0.60 mm width, maximum reachable distance outside EP {outermost:.6f} mm")
print(f"A 0.60 mm land needs {radius:.3f} mm before mask allowance")

if args.svg:
    x, y = ep.centroid.coords[0]
    vias = [Point(e["x"], e["y"]).buffer(radius) for e in board
            if e["type"] == "pcb_via" and ep.covers(Point(e["x"], e["y"]))]
    assert len(vias) == 2
    def paths(geometry, color, opacity=1):
        parts = getattr(geometry, "geoms", [geometry])
        return "".join(p.simplify(0.001, preserve_topology=True).svg(scale_factor=0.001, fill_color=color, opacity=opacity) for p in parts)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x-4} {-y-4} 8 8">'
           f'<rect x="{x-4}" y="{-y-4}" width="8" height="8" fill="#f5f3ee"/>'
           '<g transform="scale(1,-1)">'
           + paths(domain, "#9fcfa7") + paths(ep, "#d9a863")
           + paths(foreign, "#8e725f") + paths(unary_union(vias), "#225978") + '</g></svg>')
    args.svg.write_text(svg)
