"""Verify the phase-A winding against plotted copper, drill and the native Kelvin pad-cut result."""
import argparse
import gzip
import json
import math
import sys
import runpy
from pathlib import Path

from shapely.geometry import LineString, Point
from shapely.ops import unary_union


def verify(board, directory):
    here = Path(__file__).resolve().parent
    artwork = runpy.run_path(str(here.parent / "compact-locality-routing/check-usb-bypass.py"))["artwork"]
    source = json.loads(board.read_bytes())
    saved = json.loads(gzip.decompress((here / "copper.json.gz").read_bytes()))
    traces = [t for t in saved["tracks"] if t["net"] == "A_PLUS" and t["width"] == 0.45]
    assert len(traces) == 5
    files = {"top": "F_Cu", "inner2": "In2_Cu", "bottom": "B_Cu"}
    foils = {layer: artwork(directory / (file + ".gbr")) for layer, file in files.items()}
    plated = artwork(directory / "drill-L1-L4.drl", drill=True)
    holes = plated.union(artwork(directory / "drill_npth.drl", drill=True))
    edges = {}
    length = 0
    for t in traces:
        path = LineString(t["points"])
        length += path.length
        for point in (t["points"][0], t["points"][-1]):
            edges.setdefault(tuple(point), []).append(t["layer"])
        # 0.2 micrometre inset accounts for Gerber coordinate rounding and arc tessellation.
        sweep = path.buffer(0.45 / 2 - 0.0002, quad_segs=96)
        assert foils[t["layer"]].buffer(0.00004).covers(sweep)
    transfers = [xy for xy, layers in edges.items() if len(layers) == 2 and len(set(layers)) == 2]
    assert len(transfers) == 4
    barrels = [Point(xy).buffer(0.15 + 0.0002, quad_segs=96) for xy in transfers]
    for xy in transfers:
        candidates = [v for v in source if v["type"] == "pcb_via" and math.dist(xy, (v["x"], v["y"])) < 0.00001]
        assert len(candidates) == 1 and candidates[0]["hole_diameter"] == 0.3 and candidates[0]["outer_diameter"] >= 0.45
        assert sum(h.covers(Point(xy)) for h in plated.geoms) == 1
    unrelated = holes.difference(unary_union(barrels))
    for t in traces:
        assert not unrelated.intersects(LineString(t["points"]).buffer(0.225 - 0.0002, quad_segs=96))
    scripts = here.parents[1] / "scripts"
    sys.path.insert(0, str(scripts))
    from routing_geometry import pad_cut_topology, resolve_copper_nets
    from native_sources import source_owner_names

    pad_shape = runpy.run_path(str(scripts / "inspect-copper.py"))["pad_shape"]
    source = resolve_copper_nets(source)
    owners = source_owner_names(source)
    pins = {e["source_port_id"]: e for e in source if e["type"] == "source_port"}
    ports = {}
    for port in (e for e in source if e["type"] == "pcb_port"):
        pin = pins[port["source_port_id"]]
        ports[(owners[pin["source_component_id"]], pin["name"])] = port
    for shunt_pin, sense_pin, winding in (("pin1", "IN_POS", ("U_DRV", "OUT1A")), ("pin2", "IN_NEG", ("J_MOTOR", "A_PLUS"))):
        shunt = ports["R_SHUNT_A", shunt_pin]
        pad, = [e for e in source if e["type"] == "pcb_smtpad" and e.get("pcb_port_id") == shunt["pcb_port_id"]]
        result = pad_cut_topology(source, pins[shunt["source_port_id"]]["subcircuit_connectivity_map_key"],
                                  shunt["pcb_port_id"], ports["U_IA", sense_pin]["pcb_port_id"], ports[winding]["pcb_port_id"],
                                  pad_shape(pad), pad["layer"], pad_shape)
        assert result["all_three_terminals_connected_before_cut"] and result["actual_shunt_pad_is_required_pickup"]
    return {"winding_xy_mm": length, "track_width_mm": 0.45, "transfers_mm": transfers, "layers": list(foils),
            "phase_a_independent_pickups": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("board", "directory"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.board, args.directory), indent=2))
