"""Compare the fresh compact PCB with its reviewed design, actual copper and plated holes."""
import argparse
import hashlib
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("board", type=Path)
parser.add_argument("native", type=Path)
parser.add_argument("cam", type=Path)
parser.add_argument("expected", type=Path)
parser.add_argument("--require-complete", action="store_true")
args = parser.parse_args()
native, cam, expected = (json.loads(f.read_bytes()) for f in (args.native, args.cam, args.expected))
digest = hashlib.sha256(args.board.read_bytes()).hexdigest()
if any(value != digest for value in (native["input_sha256"], cam["input_sha256"], expected["board_sha256"])):
    raise ValueError("Native and plotted checks must use the exact reviewed TSX board")
groups = {row["net"]: len(row["islands"]) for row in native["disconnected_nets"]}
if groups != cam["open_nets_by_terminal_island_count"] or groups != expected["open_groups"]:
    raise ValueError(f"Changed open terminal groups {groups}")
for report, fields in (
    (native, ("shorts", "clearance_violations", "disconnected_reference_groups", "drill_spacing_violations",
              "hole_trace_violations", "screw_keepout_violations", "board_edge_violations", "missing_terminals", "unsupported")),
    (cam, ("terminal_shorted_net_groups", "named_region_clearance_errors", "disconnected_reference_groups",
           "drill_shape_or_position_mismatches", "missing_pins", "missing_endpoints", "unseen_source_nets")),
):
    for field in fields:
        if report[field]:
            raise ValueError(f"{field} failed: {report[field]}")
vias = cam["through_via_plots"]
if (vias["via_count"] != expected["via_count"] or vias["matched_drills"] != native["pcb_vias"]
        or vias["via_count"] != native["pcb_vias"] or vias["errors"] or vias["design_pad_min_mm"] < 0.45
        or vias["circular_plated_drill_mm"] != 0.30
        or vias["complete_nominal_rings_by_layer"] != dict.fromkeys(("top", "inner1", "inner2", "bottom"), native["pcb_vias"])):
    raise ValueError(f"Through-via readback failed: {vias}")
for side in ("top", "bottom"):
    actual = cam["surfaces"][side]["via_drills_exposed_by_mask"]
    if set(actual) != set(expected["exposed_bores"][side]):
        raise ValueError(f"Changed {side} mask exposures: {actual}")
usb = cam["usb_ground_reference"]
if not usb["full_width_coverage_pass"] or usb["fully_covered_segments"] != usb["segments"]:
    raise ValueError("Existing USB copper lost its modeled ground reference")
print(f"{cam['terminal_net_count']-len(groups)}/{cam['terminal_net_count']} nets connected. Open terminal groups: {groups}")
if args.require_complete and (groups or not cam["cam_checks_pass"]):
    raise SystemExit("Electrical release is blocked by open nets or manufacturing plot findings")
