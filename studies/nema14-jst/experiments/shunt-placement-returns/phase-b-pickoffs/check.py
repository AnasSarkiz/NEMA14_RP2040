"""Verify the voltage pickoffs against the native board and plotted artwork."""
import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
for flag in ("baseline", "board", "native", "cam", "drc", "output"):
    parser.add_argument(flag, type=Path)
args = parser.parse_args()
load = lambda p: json.loads(p.read_bytes())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
delta = load(Path(__file__).with_name("delta.json"))
assert sha(args.baseline) == delta["baseCopperSha256"]
assert sha(args.board) == delta["trialBoardSha256"]
baseline, board = load(args.baseline), load(args.board)
native, cam, drc = map(load, (args.native, args.cam, args.drc))
assert native["input_sha256"] == cam["input_sha256"] == sha(args.board)
assert native["geometric_clearance_pass"] and native["endpoint_coverage_pass"]
assert not native["disconnected_reference_groups"] and not cam["disconnected_reference_groups"]
assert not any(cam[k] for k in ("terminal_shorted_net_groups", "named_region_clearance_errors",
    "drill_shape_or_position_mismatches", "missing_endpoints", "missing_pins", "isolated_pad_errors"))
assert cam["assigned_plotted_ports"] == 336 and cam["terminal_net_count"] == 70
assert cam["usb_ground_reference"]["full_width_coverage_pass"]
assert all(layer["pass"] for layer in cam["silkscreen_coverage"].values())
assert Counter(v["type"] for v in drc["violations"]) == {"lib_footprint_issues": 116}
assert len(drc["unconnected_items"]) == 72
rows = lambda data, kind: [r for r in data if r["type"] == kind]
changed = {k for k in {r["type"] for r in baseline + board} if rows(baseline,k) != rows(board,k)}
assert changed == {"pcb_trace","pcb_via","pcb_copper_pour"}
base_traces = {r["pcb_trace_id"]: r for r in rows(baseline,"pcb_trace")}
traces = rows(board,"pcb_trace")
assert set(base_traces) <= {t["pcb_trace_id"] for t in traces}
new = [t for t in traces if t["pcb_trace_id"] not in base_traces]
moved = [t for t in traces if t["pcb_trace_id"] in base_traces and t != base_traces[t["pcb_trace_id"]]]
names = {n["source_net_id"]:n["name"] for n in rows(board,"source_net")}
assert {names[t["source_net_id"]] for t in moved} == {"TEMP_SDA", "ENABLE_N"} and len(moved)==2
assert all({p["layer"] for p in t["route"]} == {"inner2"} for t in moved)
assert len(new) == 6
opens = {d["net"]:d["islands"] for d in native["disconnected_nets"]}
assert len(opens) == 28 and set(opens) == set(cam["open_nets_by_terminal_island_count"])
report = {}
targets = {"B_DRV_PLUS": ("R_SHUNT_B.pin1", "U_IB.IN_POS", "U_DRV.OUT2A"),
           "B_PLUS": ("R_SHUNT_B.pin2", "U_IB.IN_NEG", "J_MOTOR.B_PLUS")}
for net, (shunt, amplifier, power) in targets.items():
    assert {frozenset(x) for x in opens[net]} == {frozenset((shunt, amplifier)), frozenset((power,))}
    assert cam["open_nets_by_terminal_island_count"][net] == 2
    routes = [r["route"] for r in new if names[r["source_net_id"]] == net]
    assert Counter(r[0]["layer"] for r in routes) == {"top":2, "inner2":1}
    length = Counter()
    for route in routes:
        layer = route[0]["layer"]
        assert all(p["route_type"]=="wire" and p["width"]==.20 and p["layer"]==layer for p in route)
        length[layer] += math.fsum(math.hypot(b["x"]-a["x"], b["y"]-a["y"]) for a,b in zip(route,route[1:]))
    report[net] = {"connected": [shunt,amplifier], "open_power_terminal": power,
                   "trace_length_mm_by_layer": dict(length), "length_excluding_barrels_mm": sum(length.values())}
old_vias = rows(baseline,"pcb_via")
vias = rows(board,"pcb_via")
assert vias[:len(old_vias)] == old_vias and len(vias) == len(old_vias)+4 == 164
fresh = vias[len(old_vias):]
assert Counter(names[v["source_net_id"]] for v in fresh) == {"B_PLUS":2,"B_DRV_PLUS":2}
readback = cam["through_via_plots"]
assert not readback["errors"] and readback["matched_drills"] == len(vias)
assert set(readback["complete_nominal_rings_by_layer"].values()) == {len(vias)}
assert readback["design_pad_min_mm"] == .45 and readback["circular_plated_drill_mm"] == .30
top,bottom = (cam["surfaces"][s] for s in ("top","bottom"))
exposed = set(top["via_drills_exposed_by_mask"])
assert len(exposed)==5 and not bottom["via_drills_exposed_by_mask"]
assert not exposed.intersection(v["pcb_via_id"] for v in fresh)
assert (top["declared_paste_apertures"],bottom["declared_paste_apertures"]) == (355,0)
assert not bottom["stencil_and_mask_screen"]["paste_openings"] and not bottom["probes_with_paste"]
result = {"board_sha256": sha(args.board), "baseline_sha256": sha(args.baseline),
          "pickoffs": report, "changed_native_record_types": sorted(changed),
          "new_plated_drills_mm": [[v["x"],v["y"]] for v in fresh],
          "new_exposed_via_drills": 0, "total_top_exposed_via_drills": len(exposed),
          "complete_nets":70-len(opens), "kicad_unconnected_items":len(drc["unconnected_items"])}
args.output.write_text(json.dumps(result,indent=2)+"\n")
