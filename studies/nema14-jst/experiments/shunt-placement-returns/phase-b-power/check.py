"""Measure the motor connector path and verify continuity at the shunt pickup."""
import argparse
import hashlib
import json
import math
import runpy
from collections import Counter
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
for arg in ("parent", "board", "native", "plots", "drc", "critical", "output"):
    parser.add_argument(arg, type=Path)
args = parser.parse_args()
load = lambda p: json.loads(p.read_bytes())
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
baseline, board = load(args.parent), load(args.board)
audit, cam, drc, critical = map(load, (args.native, args.plots / "cam-readback.json", args.drc, args.critical))
delta = load(Path(__file__).with_name("delta.json"))
assert digest(args.parent) == delta["baseCopperSha256"]
assert digest(args.board) == delta["trialBoardSha256"] == audit["input_sha256"] == cam["input_sha256"] == critical["board_sha256"]
rows = lambda data, kind: [r for r in data if r["type"] == kind]
kinds = {r["type"] for r in baseline + board}
assert {k for k in kinds if rows(board,k) != rows(baseline,k)} == {"pcb_trace","pcb_via","pcb_copper_pour"}
assert audit["geometric_clearance_pass"] and audit["endpoint_coverage_pass"] and not audit["disconnected_reference_groups"]
assert not any(cam[k] for k in ("terminal_shorted_net_groups","named_region_clearance_errors","missing_pins",
                               "missing_endpoints","isolated_pad_errors","disconnected_reference_groups","drill_shape_or_position_mismatches"))
assert cam["terminal_net_count"] == 70 and cam["assigned_plotted_ports"] == 336
opens = {r["net"]:r["islands"] for r in audit["disconnected_nets"]}
assert len(opens) == 27 and set(opens) == set(cam["open_nets_by_terminal_island_count"])
assert "B_PLUS" not in opens and "GND" not in opens
assert {frozenset(group) for group in opens["B_DRV_PLUS"]} == {frozenset(["R_SHUNT_B.pin1","U_IB.IN_POS"]),frozenset(["U_DRV.OUT2A"])}
assert cam["usb_ground_reference"]["full_width_coverage_pass"]
assert all(v["pass"] for v in cam["silkscreen_coverage"].values())
assert critical["routed_return_width_and_continuity_verified"] and critical["return_corridor_screen_pass"]
pickup = next(p for p in critical["kelvin_pickups"] if p["branch"] == "KELVIN_B_NEG")
cut = pickup["pad_cut_topology"]
assert pickup["full_branch_continuity_verified"] and cut["all_three_terminals_connected_before_cut"]
assert cut["actual_shunt_pad_is_required_pickup"] and not cut["amplifier_connected_to_winding_without_shunt_pad"]
assert len(drc["unconnected_items"]) == 71 and Counter(v["type"] for v in drc["violations"]) == {"lib_footprint_issues":116}
names = {r["source_net_id"]:r["name"] for r in rows(board,"source_net")}
here = Path(__file__).resolve().parent
measure = runpy.run_path(str(here / "check-layers.py"))["measure"]
layer_report = measure(board,load(here.parents[2] / "src/layer-routing-policy.json"))
assert layer_report["pass"], layer_report["violations"]
old_traces = {r["pcb_trace_id"]:r for r in rows(baseline,"pcb_trace")}
new_traces = {r["pcb_trace_id"]:r for r in rows(board,"pcb_trace")}
assert old_traces.keys() <= new_traces.keys()
moved = [new_traces[k] for k,v in old_traces.items() if new_traces[k] != v]
assert Counter(names[r["source_net_id"]] for r in moved)=={"RUN":1,"DATA_CC1":1,"TEMP_SCL":1}
for trace in moved:
    old = old_traces[trace["pcb_trace_id"]]
    assert old["source_net_id"] == trace["source_net_id"]
    for idx in (0,-1):
        for key in ("x","y","width"):
            assert old["route"][idx][key] == trace["route"][idx][key]
added = [new_traces[k] for k in new_traces if k not in old_traces]
assert Counter(names[r["source_net_id"]] for r in added)=={"B_PLUS":5,"GND":1}
traces = [t for t in added if names[t["source_net_id"]]=="B_PLUS"]
ground = next(t for t in added if names[t["source_net_id"]]=="GND")
assert all(p["layer"]=="inner2" and p["width"]==.45 for p in ground["route"])
previous_vias = rows(baseline,"pcb_via")
all_vias = rows(board,"pcb_via")
assert all_vias[:len(previous_vias)] == previous_vias
vias = all_vias[len(previous_vias):]
assert len(vias)==4 and all(names[v["source_net_id"]]=="B_PLUS" for v in vias)
lengths = []
for trace in traces:
    route=trace["route"]
    layer,width=route[0]["layer"],route[0]["width"]
    assert all(p["route_type"]=="wire" and (p["layer"],p["width"])==(layer,width) for p in route)
    length=math.fsum(math.hypot(p["x"]-q["x"],p["y"]-q["y"]) for p,q in zip(route,route[1:]))
    lengths.append({"trace":trace["pcb_trace_id"],"layer":layer,"width_mm":width,"length_mm":length})
assert Counter((r["layer"],r["width_mm"]) for r in lengths)=={("top",.45):2,("inner2",.45):2,("bottom",.45):1}
drills=cam["through_via_plots"]
assert drills["matched_drills"]==168 and set(drills["complete_nominal_rings_by_layer"].values())=={168} and not drills["errors"]
assert drills["design_pad_min_mm"]==.45 and drills["circular_plated_drill_mm"]==.30
top,bottom=(cam["surfaces"][s] for s in ("top","bottom"))
assert not {v["pcb_via_id"] for v in vias}.intersection(top["via_drills_exposed_by_mask"])
assert len(top["via_drills_exposed_by_mask"])==5 and not bottom["via_drills_exposed_by_mask"]
assert (top["declared_paste_apertures"],bottom["declared_paste_apertures"])==(355,0)
assert not bottom["stencil_and_mask_screen"]["paste_openings"] and not bottom["probes_with_paste"]
result={"board_sha256":digest(args.board),"parent_sha256":digest(args.parent),"complete_nets":43,
        "complete_phase_net":"B_PLUS","verified_shunt_pad_cut":cut,"open_driver_terminal":"U_DRV.OUT2A",
        "kicad_unconnected_items":len(drc["unconnected_items"]),"power_route":lengths,
        "phase_inner1_mm":layer_report["phase_inner1_mm"],"main_ground_area_mm2":layer_report["main_inner1_ground_area_mm2"],
        "total_length_excluding_barrels_mm":sum(r["length_mm"] for r in lengths),
        "new_plated_drill_centers_mm":[[v["x"],v["y"]] for v in vias]}
args.output.write_text(json.dumps(result,indent=2)+"\n")
