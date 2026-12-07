"""Generate the NEMA14 JST regulator feedback routing input in a separate output file.

Run from the study: python experiments/regulator-feedback/candidate.py /tmp/reviewed-copper.json
Use this output as mechanical/compact/reviewed-copper.json in a disposable checkout
and run the normal compact build. Requires Shapely. Distances are in millimetres.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys

from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

compact = Path(__file__).resolve().parents[2] / "mechanical/compact"
original = (compact / "reviewed-copper.json").read_bytes()
if sha256(original).hexdigest() == "381873cd5132ae33de457e612c38505df9a32f232abcc8a93383a1a26c066259":
    with Path(sys.argv[1]).open("x") as output:
        json.dump(json.loads(original), output, separators=(",", ":"))
    raise SystemExit(0)
if sha256(original).hexdigest() != "113c1b5776dc4ae55a2a5a532c48c89f303488b8c973e5d412ecb484c6d1cee1":
    raise ValueError("Base placement or routing changed. Recheck the candidate on the new board.")
source = json.loads(original)
tracks = source["tracks"]
vias = source["vias"]
old_via = [2.24, -4.96]
old_paths = [t for t in tracks if t["net"] == "DATA_PRESENT" and old_via in t["points"]]
assert len(old_paths) == 2 and {t["layer"] for t in old_paths} == {"bottom", "top"}
for track in old_paths:
    tracks.remove(track)
vias.remove({"net": "DATA_PRESENT", "at": old_via, "outer": 0.6, "hole": 0.3})

# U_BUCK.FB is a sense-only branch from the positive pad of C_BUCK_OUT2.
barrels = [[2.0, -4.96], [12.64, -7.16]]
added = [
    dict(net="V3V3", layer="top", width=0.16,
         points=[[1.36, -4.96], barrels[0]], start="pcb_port_175"),
    dict(net="V3V3", layer="inner1", width=0.16,
         points=[barrels[0], [9.6, -3.32], [12.52, -4.92], [12.64, -5.4], barrels[1]]),
    dict(net="V3V3", layer="top", width=0.16,
         points=[barrels[1], [12.6, -8.16]], end="pcb_port_189"),
    dict(net="DATA_PRESENT", layer="inner1", width=0.16,
         points=[[2.08, -1.28], [1.4, -5.2], [2.24, -6.16]]),
]
tracks.extend(added)
for pos in barrels:
    vias.append(dict(net="V3V3", at=pos, outer=0.6, hole=0.3))

# Recut the actual native copper polygons, including each drilled barrel.
for region in source["plane"]:
    layer = region.get("layer", "inner1")
    before = Polygon(region["outer"], region["holes"])
    cuts = [Point(at).buffer(0.47, quad_segs=48) for at in barrels]
    cuts.extend(LineString(t["points"]).buffer(0.17 + t["width"]/2, quad_segs=48)
                for t in added if t["layer"] == layer)
    after = before.difference(unary_union(cuts))
    if after.equals(before):
        continue
    if after.geom_type == "MultiPolygon":
        islands = sorted(after.geoms, key=lambda p: -p.area)
        assert layer == "inner1" and len(islands) == 3
        assert all(abs(p.area - expected) < 1e-6 for p, expected in
                   zip(islands[1:], [4.2984219664, 2.2005121616]))
        after = islands[0]
    assert after.geom_type == "Polygon" and after.is_valid
    region.update(outer=list(after.exterior.coords)[:-1],
                  holes=[list(hole.coords)[:-1] for hole in after.interiors])

with Path(sys.argv[1]).open("x") as output:
    json.dump(source, output, separators=(",", ":"))
