"""Compare native connectivity, actual plotted copper and refilled KiCad DRC for this development build."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
for name in ("board", "native", "cam", "locality", "drc", "report"):
    parser.add_argument(name, type=Path)
args = parser.parse_args()
read = lambda p: json.loads(p.read_text())
native, cam, locality, drc = map(read, (args.native, args.cam, args.locality, args.drc))
board_hash = hashlib.sha256(args.board.read_bytes()).hexdigest()
assert native["input_sha256"] == cam["input_sha256"] == locality["board_sha256"] == board_hash
assert native["geometric_clearance_pass"] and native["endpoint_coverage_pass"]
assert not cam["named_region_clearance_errors"] and not cam["terminal_shorted_net_groups"]
assert not cam["missing_endpoints"] and not cam["drill_shape_or_position_mismatches"]
assert not cam["unreviewed_reader_warnings"] and not cam["usb_esd_narrow_connections"]
unrouted = sorted(row["net"] for row in native["disconnected_nets"])
assert unrouted == sorted(cam["open_nets_by_terminal_island_count"])
assert len(locality["rows"]) == 59 and locality["locality_screen_pass"]
assert cam["terminal_net_count"] == 70
via = cam["through_via_plots"]
assert via["design_pad_min_mm"] == 0.45 and via["circular_plated_drill_mm"] == 0.30
assert not via["errors"] and via["matched_drills"] == via["via_count"]
assert all(n == via["via_count"] for n in via["complete_nominal_rings_by_layer"].values())
assert all(v["pass"] for v in cam["silkscreen_coverage"].values())
for face, count in (("top", 355), ("bottom", 0)):
    side = cam["surfaces"][face]
    assert side["declared_paste_apertures"] == count
    assert not any(side[k] for k in ("dnp_lands_with_paste", "probes_with_paste", "fitted_lands_without_paste"))
    assert max(side["native_minus_plotted_paste_mm2"], side["plotted_minus_native_paste_mm2"]) <= .001
violations = Counter(row["type"] for row in drc["violations"])
assert set(violations) <= {"lib_footprint_issues"}
assert not any(row["severity"] == "error" for row in drc["violations"])
report = {
    "board_sha256": board_hash,
    "placement_targets_passed": len(locality["rows"]),
    "connected_nets": 70 - len(unrouted),
    "open_nets": unrouted,
    "native_and_plotted_short_groups": 0,
    "native_and_plotted_copper_clearance_errors": 0,
    "plotted_vias": via,
    "paste_apertures_top_bottom": [355, 0],
    "kicad_version": drc["kicad_version"],
    "kicad_unconnected_items": len(drc["unconnected_items"]),
    "kicad_findings": dict(violations),
    "manufacturing_qualified": False,
}
args.report.write_text(json.dumps(report, indent=2) + "\n")
