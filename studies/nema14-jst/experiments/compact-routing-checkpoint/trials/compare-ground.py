"""Compare ground-barrel connectivity at six widths on two independently plotted boards."""
import argparse
import itertools
import json
import runpy
from pathlib import Path

from shapely.geometry import Point
from shapely.ops import unary_union
from shapely.strtree import STRtree

EXPERIMENTS = Path(__file__).resolve().parents[2]
artwork = runpy.run_path(str(EXPERIMENTS / "compact-locality-routing/check-usb-bypass.py"))["artwork"]
WIDTHS = (0, 0.20, 0.30, 0.45, 0.60, 1.00)


def ground_sites(board):
    rows = json.loads(board.read_bytes())
    ground = {e["source_net_id"] for e in rows if e["type"] == "source_net" and e["name"] == "GND"}
    if len(ground) != 1:
        raise ValueError("Expected one GND source net")
    sites = {e["pcb_via_id"]: Point(e["x"], e["y"]) for e in rows
             if e["type"] == "pcb_via" and e.get("source_net_id") in ground}
    if not sites:
        raise ValueError("Board has no named ground via witnesses")
    return sites


def measured_pairs(sites, plots, names):
    layers = []
    for filename in ("In1_Cu.gbr", "F_Cu.gbr"):
        foil = artwork(plots / filename)
        polygons = list(getattr(foil, "geoms", [foil]))
        index = STRtree(polygons)
        occupied = {int(i) for p in sites.values() for i in index.query(p, predicate="intersects")}
        layers.append(unary_union([polygons[i] for i in occupied]))
    result = {}
    for width in WIDTHS:
        per_layer = []
        for metal in layers:
            interior = metal.buffer(-width / 2, quad_segs=48) if width else metal
            pieces = list(getattr(interior, "geoms", [interior]))
            index = STRtree(pieces)
            groups = {}
            for name, point in sites.items():
                for polygon in index.query(point, predicate="intersects"):
                    groups.setdefault(int(polygon), []).append(name)
            per_layer.append({pair for group in groups.values() for pair in itertools.combinations(sorted(group), 2)})
        # Top and inner1 may join only at an actual plated ground via. Include any
        # new GND vias as possible links, but compare the original witness pairs.
        parent = {name: name for name in sites}

        def root(name):
            while parent[name] != name:
                parent[name] = parent[parent[name]]
                name = parent[name]
            return name

        for a, b in per_layer[0] | per_layer[1]:
            parent[root(b)] = root(a)
        combined = {p for p in itertools.combinations(sorted(names), 2) if root(p[0]) == root(p[1])}
        inner = {p for p in per_layer[0] if p[0] in names and p[1] in names}
        result[width] = {"inner1": inner, "inner1_plus_top": combined}
    return result


def compare(control, control_plots, trial, trial_plots):
    original, current = ground_sites(control), ground_sites(trial)
    if not original.keys() <= current.keys():
        raise ValueError("Missing original ground barrel: " + str(sorted(original.keys() - current.keys())))
    before = measured_pairs(original, control_plots, original)
    after = measured_pairs(current, trial_plots, original)
    losses = 0
    for width in WIDTHS:
        counts = []
        for layer, pairs in before[width].items():
            dropped = pairs - after[width][layer]
            counts.append(f"{layer} {len(pairs) - len(dropped)}/{len(pairs)}")
            losses += len(dropped)
        print(f"{width:.2f} mm: " + ", ".join(counts))
    return losses


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("control", "control_plots", "trial", "trial_plots"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if compare(args.control, args.control_plots, args.trial, args.trial_plots):
        raise SystemExit("Ground connections at the original widths have been lost")
