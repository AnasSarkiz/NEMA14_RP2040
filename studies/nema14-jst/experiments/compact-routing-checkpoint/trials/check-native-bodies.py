"""Screen the fitted package bodies and top courtyards on a newly built compact PCB."""
import argparse
import hashlib
import itertools
import json
import math
import subprocess
from pathlib import Path

from shapely.geometry import Polygon
from shapely.ops import unary_union


def verify_meshes(models):
    for url, model in models.items():
        if not url.startswith("https://modelcdn.tscircuit.com/easyeda_models/assets/"):
            raise ValueError(f"Unknown model host or collection: {url}")
        data = subprocess.check_output(
            ["curl", "--fail", "--silent", "--show-error", "--retry", "1", "--max-time", "45", url]
        )
        if hashlib.sha256(data).hexdigest() != model["sha256"]:
            raise ValueError(f"Native supplier model content changed at {url}")
        coords = [tuple(map(float, line.split()[1:4])) for line in data.splitlines()
                  if line.startswith(b"v ")]
        bounds = [[func(axis) for axis in zip(*coords)] for func in (min, max)]
        if bounds != model["bounds"]:
            raise ValueError(f"Vertex bounds differ at {url}")


def body_bounds(cad, models):
    url = cad["model_obj_url"]
    if url not in models:
        raise ValueError(f"No reviewed supplier bounds for {url}")
    rotation = cad["rotation"]
    if rotation["x"] or rotation["y"] or cad.get("model_unit_to_mm_scale_factor", 1) != 1:
        raise ValueError(f"Unsupported top-side CAD transform on {cad['cad_component_id']}")
    origin, place = cad["model_origin_position"], cad["position"]
    angle = math.radians(rotation["z"])
    cs, sn = math.cos(angle), math.sin(angle)
    corners = []
    for x, y, z in itertools.product(*zip(*models[url]["bounds"])):
        x, y, z = x - origin["x"], y - origin["y"], z - origin["z"]
        corners.append((place["x"] + cs*x - sn*y, place["y"] + sn*x + cs*y, place["z"] + z))
    return tuple(tuple(func(axis) for axis in zip(*corners)) for func in (min, max))


def gap(a, b):
    return math.hypot(*(max(0, lo-hi2, lo2-hi)
                        for lo, hi, lo2, hi2 in zip(*a, *b)))


def check(board, models):
    names = {e["source_component_id"]: e["name"] for e in board if e["type"] == "source_component"}
    fitted = {e["pcb_component_id"]: names[e["source_component_id"]]
              for e in board if e["type"] == "pcb_component" and not e["do_not_place"]}
    bodies = {}
    outlines = {n: [] for n in fitted.values()}
    for e in board:
        name = fitted.get(e.get("pcb_component_id"))
        if name is None:
            continue
        if e["type"] == "cad_component":
            if name in bodies:
                raise ValueError(f"Duplicate CAD component for {name}")
            bodies[name] = body_bounds(e, models)
        if e["type"] == "pcb_courtyard_outline" and e["layer"] == "top":
            outlines[name].append(Polygon([(v["x"], v["y"]) for v in e["outline"]]))
    if set(bodies) != set(outlines) or not all(outlines.values()):
        raise ValueError("A fitted component is missing its CAD body or top courtyard")
    courts = {n: unary_union(gs) for n, gs in outlines.items()}
    if not all(g.is_valid for g in courts.values()):
        raise ValueError("Invalid top courtyard polygon")
    distances = {}
    for a, b in itertools.combinations(sorted(bodies), 2):
        d = gap(bodies[a], bodies[b])
        if d <= 0 or courts[a].intersection(courts[b]).area > 1e-8:
            raise ValueError(f"Review fitted-body bounds or courtyard intersection: {a} / {b}")
        distances[a,b] = d
    closest = min(distances, key=distances.get)
    print(f"{len(bodies)} fitted bodies, {len(distances)} pairs. Closest nominal body bounds "
          f"{'/'.join(closest)} at {distances[closest]:.6f} mm.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("--verify-models", action="store_true",
                        help="Download the reviewed OBJ files and verify their hashes and bounds")
    args = parser.parse_args()
    models = json.loads(Path(__file__).with_name("native-model-bounds.json").read_bytes())
    if args.verify_models:
        verify_meshes(models)
    check(json.loads(args.board.read_bytes()), models)
