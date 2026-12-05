"""Clip only the new through-via antipads from the hash-checked candidate ground plane."""
import sys
import json
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

data = json.load(sys.stdin)
clearance = unary_union([Point(x, y).buffer(0.47, quad_segs=64) for x, y in data["vias"]])
out = []
for original in data["plane"]:
    clipped = Polygon(original["outer"], original["holes"]).difference(clearance)
    if clipped.geom_type != "Polygon" or not clipped.is_valid:
        raise ValueError("New via antipads changed ground plane topology")
    out.append({"outer": list(clipped.exterior.coords)[:-1], "holes": [list(r.coords)[:-1] for r in clipped.interiors]})
json.dump(out, sys.stdout)
