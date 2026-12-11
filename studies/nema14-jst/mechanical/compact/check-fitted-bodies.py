"""Check conservative fitted-part bounds in the delivered assembly GLB, in millimetres."""
import csv
import hashlib
import itertools
import json
import math
import struct
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
model = (root / "nema14-jst-board-motor.glb").read_bytes()
magic, version, total, size, chunk = struct.unpack_from("<4sIII4s", model)
assert (magic, version, total, chunk) == (b"glTF", 2, len(model), b"JSON")
scene = json.loads(model[20:20 + size])
nodes = {node["name"]: node for node in scene["nodes"]}
with (root / "assembly-review/placements.csv").open() as placements:
    names = sorted(row["Designator"] for row in csv.DictReader(placements))


def part_boxes(name):
    node = nodes[name]
    index = scene["nodes"].index(node)
    assert index in scene["scenes"][scene.get("scene", 0)]["nodes"]
    assert "children" not in node and "matrix" not in node
    # gltfpack bakes the component rotations into this board's millimetre coordinates.
    assert node.get("rotation", [0, 0, 0, 1]) == [0, 0, 0, 1]
    assert node.get("scale", [1, 1, 1]) == [1, 1, 1]
    origin = node.get("translation", [0, 0, 0])
    boxes = []
    for primitive in scene["meshes"][node["mesh"]]["primitives"]:
        accessor = scene["accessors"][primitive["attributes"]["POSITION"]]
        boxes.append(tuple(tuple(bound + offset for bound, offset in zip(accessor[edge], origin))
                           for edge in ("min", "max")))
    return boxes


def box_gap(a, b):
    separations = (max(0, a[0][i] - b[1][i], b[0][i] - a[1][i]) for i in range(3))
    return math.hypot(*separations)


pieces = {name: part_boxes(name) for name in names}
distances = {}
for a, b in itertools.combinations(names, 2):
    distances[a, b] = min(box_gap(x, y) for x in pieces[a] for y in pieces[b])
ordered = sorted(distances, key=distances.get)
warned = [("R_SHUNT_A", "C_IADC_B"), ("C_TEMP", "D_PWR")]
report = {
    "assembly_sha256": hashlib.sha256(model).hexdigest(),
    "method": "Pairwise distance between translated per-material 3D bounding boxes from the exact delivered GLB. Each value is a lower bound for nominal model separation. This does not include manufacturing tolerances.",
    "fitted_components": len(names),
    "pairs_screened": len(distances),
    "unresolved_pairs": [list(pair) for pair in ordered if distances[pair] <= 0],
    "smallest_gaps_mm": [[a, b, round(distances[a, b], 6)] for a, b in ordered[:8]],
    "builder_warning_pairs_mm": [[a, b, round(distances[tuple(sorted((a, b)))], 6)] for a, b in warned],
}
print(json.dumps(report, indent=2))
sys.exit(bool(report["unresolved_pairs"]))
