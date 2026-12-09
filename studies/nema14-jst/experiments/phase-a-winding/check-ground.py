"""Preserve the control board's plotted inner1 ground connections at each width."""
import gzip
import itertools
import json
import runpy
import sys
from pathlib import Path

from shapely.geometry import Point
from shapely.ops import unary_union

here = Path(__file__).resolve().parent
artwork = runpy.run_path(str(here.parent / "compact-locality-routing/check-usb-bypass.py"))["artwork"]
control = json.loads(gzip.decompress((here.parent / "paired-shunt-returns/copper.json.gz").read_bytes()))
centres = [Point(v["at"]) for v in control["vias"] if v["net"] == "GND"]
assert len(centres) == 54


def connected_pairs(directory):
    foil = artwork(directory / "In1_Cu.gbr")
    metal = unary_union([p for p in getattr(foil, "geoms", [foil]) if any(p.covers(c) for c in centres)])
    result = {}
    for width in (0, 0.20, 0.30, 0.45, 0.60, 1.00):
        eroded = metal.buffer(-width / 2, quad_segs=48) if width else metal
        pairs = set()
        for region in getattr(eroded, "geoms", [eroded]):
            pairs.update(itertools.combinations([i for i, c in enumerate(centres) if region.covers(c)], 2))
        result[width] = pairs
    return result


control_plots, candidate_plots = map(Path, sys.argv[1:])
before, after = connected_pairs(control_plots), connected_pairs(candidate_plots)
for width, expected in before.items():
    assert expected <= after[width], f"Lost reviewed inner1 ground pairs at {width} mm"
    print(f"{width:.2f} mm: preserved {len(expected)} ground pairs")
