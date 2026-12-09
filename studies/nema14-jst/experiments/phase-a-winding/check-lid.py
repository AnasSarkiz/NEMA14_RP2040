"""Check the fitted enable resistor and the USB backing in the newly generated assembly."""
import hashlib
import json
import math
import sys
from pathlib import Path

import manifold3d as md
import numpy as np
import trimesh
from shapely.geometry import LineString, Polygon

assembly, = map(Path, sys.argv[1:])
study = Path(__file__).resolve().parents[2]
native = json.loads(assembly.read_bytes())
source, = [e for e in native if e["type"] == "source_component" and e.get("name") == "R_ENABLE"]
resistor, = [e for e in native if e["type"] == "cad_component" and e.get("source_component_id") == source["source_component_id"]]
lid, = [e for e in native if e.get("cad_component_id") == "compact_mechanical_lid_cad"]


def solid(mesh):
    result = md.Manifold(md.Mesh(np.ascontiguousarray(mesh.vertices, dtype=np.float32),
                                 np.ascontiguousarray(mesh.faces, dtype=np.uint32)))
    assert result.status() == md.Error.NoError and result.volume() > 0
    return result


vertices = np.array([p["vertices"] for p in lid["model_jscad"]["shape"]["polygons"]]).reshape(-1, 3)
vertices[:, 2] += 7.1
cover = solid(trimesh.Trimesh(vertices=vertices, faces=np.arange(len(vertices)).reshape(-1, 3)))
assert np.allclose(cover.bounding_box(), [-17.5, -17.5, 6.2, 17.5, 17.5, 15.8], atol=0.00001)
url = resistor["model_obj_url"].split("?cachebust_origin=")[0].split("&cachebust_origin=")[0]
digest = json.loads((study / "mechanical/compact/model-hashes.json").read_bytes())[url]
objects = (p for folder in (study / "imports/supplier", study.parents[1] / "imports/supplier") for p in folder.glob("*/*.obj"))
obj = next(p for p in objects if hashlib.sha256(p.read_bytes()).hexdigest() == digest)
xyz = lambda record: np.array([record[a] for a in "xyz"])
points = np.array([list(map(float, line.split()[1:4])) for line in obj.read_text().splitlines() if line.startswith("v ")])
points -= xyz(resistor["model_origin_position"])
rotation = trimesh.transformations.euler_matrix(*np.radians(xyz(resistor["rotation"])), axes="sxyz")[:3, :3]
points = points @ rotation.T + xyz(resistor["position"]) + [0, 0, 7.1]
body = solid(trimesh.convex.convex_hull(points))
gap = body.min_gap(cover, 2)
assert gap >= 0.30, f"R_ENABLE has only {gap:.3f} mm room below the USB backing"


def rib_width(y, z, x0, x1):
    polygons = [Polygon(coords) for coords in cover.slice(z).to_polygons()]
    # Use section parity so apertures and holes retain their original polarity.
    mesh_section = Polygon()
    for polygon in polygons:
        mesh_section = mesh_section.symmetric_difference(polygon)
    return mesh_section.intersection(LineString([(x0, y), (x1, y)])).length


for y, z, low, high, expected in ((15.1, 8.25, 1.4, 4.2, 1.94), (15.1, 8.60, 1.4, 4.2, 2.70),
                                  (16.55, 9.5, 0, 6, 1.00)):
    assert math.isclose(rib_width(y, z, low, high), expected, abs_tol=0.002)
print(f"R_ENABLE has {gap:.3f} mm nominal lid clearance; USB backing and nose sections pass.")
