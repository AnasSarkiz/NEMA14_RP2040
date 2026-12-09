"""Check the phase-B winding, all four Kelvin pickups, and the relocated probe's ground path."""
import argparse
import gzip
import hashlib
import itertools
import json
import math
import runpy
import sys
from pathlib import Path

from shapely.geometry import LineString, Point
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parent / "phase-a-winding"
WIDTHS = (0, 0.20, 0.30, 0.45, 0.60, 1.00)
OLD_VIA = (-1.4949778916448595, -10.800227307404528)
NEW_VIA = (-8.019363375953994, -12.027236209377625)


def saved_copper(directory):
    return json.loads(gzip.decompress((directory / "copper.json.gz").read_bytes()))


def measure_groups(foil, centres):
    copper = unary_union([region for region in getattr(foil, "geoms", [foil])
                          if any(region.covers(point) for point in centres)])
    pairs = {}
    for width in WIDTHS:
        web = copper.buffer(-width / 2, quad_segs=48) if width else copper
        groups = [tuple(i for i, point in enumerate(centres) if region.covers(point))
                  for region in getattr(web, "geoms", [web])]
        pairs[width] = {pair for group in groups for pair in itertools.combinations(group, 2)}
    return pairs


def check(control_plots, trial_plots, native):
    artwork = runpy.run_path(str(HERE.parent / "compact-locality-routing/check-usb-bypass.py"))["artwork"]
    original, current = saved_copper(REFERENCE), saved_copper(HERE)
    old = [tuple(v["at"]) for v in original["vias"] if v["net"] == "GND"]
    new = [tuple(v["at"]) for v in current["vias"] if v["net"] == "GND"]
    assert len(set(old)) == len(set(new)) == 54
    assert set(old) - set(new) == {OLD_VIA} and set(new) - set(old) == {NEW_VIA}
    matched = [Point(NEW_VIA if xy == OLD_VIA else xy) for xy in old]
    before = measure_groups(artwork(control_plots / "In1_Cu.gbr"), [Point(xy) for xy in old])
    after = measure_groups(artwork(trial_plots / "In1_Cu.gbr"), matched)
    preserved = {}
    for width in WIDTHS:
        missing = before[width] - after[width]
        assert not missing, f"{len(missing)} ground pairs lost at {width:.2f} mm"
        preserved[f"{width:.2f}"] = len(before[width])

    board = json.loads(native.read_bytes())
    drill = artwork(trial_plots / "drill-L1-L4.drl", drill=True)
    centre = Point(NEW_VIA)
    assert sum(shape.covers(centre) for shape in drill.geoms) == 1
    barrel, = [v for v in board if v["type"] == "pcb_via"
               and math.dist((v["x"], v["y"]), NEW_VIA) < 0.00001]
    assert barrel["hole_diameter"] == 0.30 and barrel["outer_diameter"] == 0.45
    ground_contacts = [t for t in current["tracks"] if t["net"] == "GND" and t["layer"] == "top"
                       and t["width"] >= 0.35 and LineString(t["points"]).distance(centre) < t["width"] / 2]
    assert ground_contacts
    for layer in ("F_Cu", "In1_Cu"):
        assert artwork(trial_plots / f"{layer}.gbr").buffer(0.00004).covers(centre.buffer(0.2248))

    branch = [t for t in current["tracks"] if t.get("sourceBranch") == "POWER_B_DRV"]
    assert len(branch) == 3 and all(t["width"] == 0.45 for t in branch)
    foils = {layer: artwork(trial_plots / name) for layer, name in
             (("top", "F_Cu.gbr"), ("inner2", "In2_Cu.gbr"))}
    for t in branch:
        sweep = LineString(t["points"]).buffer(0.2248, quad_segs=96)
        assert foils[t["layer"]].buffer(0.00004).covers(sweep)
    sys.path.insert(0, str(HERE.parents[1] / "scripts"))
    from routing_geometry import pad_cut_topology, resolve_copper_nets
    from native_sources import source_owner_names

    board = resolve_copper_nets(board)
    owners = source_owner_names(board)
    pins = {p["source_port_id"]: p for p in board if p["type"] == "source_port"}
    ports = {}
    for port in (p for p in board if p["type"] == "pcb_port"):
        pin = pins[port["source_port_id"]]
        ports[owners[pin["source_component_id"]], pin["name"]] = port
    pad_shape = runpy.run_path(str(HERE.parents[1] / "scripts/inspect-copper.py"))["pad_shape"]
    for phase, driver_pin in (("A", "OUT1A"), ("B", "OUT2A")):
        for shunt_pin, amp_pin, power_pin in (
            ("pin1", "IN_POS", ("U_DRV", driver_pin)),
            ("pin2", "IN_NEG", ("J_MOTOR", phase + "_PLUS")),
        ):
            shunt = ports["R_SHUNT_" + phase, shunt_pin]
            pad, = [p for p in board if p["type"] == "pcb_smtpad"
                    and p.get("pcb_port_id") == shunt["pcb_port_id"]]
            topology = pad_cut_topology(
                board, pins[shunt["source_port_id"]]["subcircuit_connectivity_map_key"],
                shunt["pcb_port_id"], ports["U_I" + phase, amp_pin]["pcb_port_id"],
                ports[power_pin]["pcb_port_id"], pad_shape(pad), pad["layer"], pad_shape)
            assert topology["all_three_terminals_connected_before_cut"]
            assert topology["actual_shunt_pad_is_required_pickup"]
    return {"board_sha256": hashlib.sha256(native.read_bytes()).hexdigest(), "ground_pairs_preserved_by_width_mm": preserved,
            "unchanged_ground_sites": 53, "relocated_ground_site_from_mm": OLD_VIA,
            "relocated_ground_site_to_mm": NEW_VIA, "ground_site_move_mm": math.dist(OLD_VIA, NEW_VIA),
            "new_ground_site_top_contact_width_mm": max(t["width"] for t in ground_contacts),
            "phase_b_driver_to_shunt_xy_mm": sum(LineString(t["points"]).length for t in branch),
            "phase_b_driver_width_mm": 0.45, "independent_kelvin_pickups": 4}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("control_plots", "trial_plots", "native"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    print(json.dumps(check(**vars(args)), indent=2))
