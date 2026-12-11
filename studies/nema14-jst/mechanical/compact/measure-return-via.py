"""Measure the off-land via window for a wide return at the A4988 exposed pad.

Only the driver's lands constrain this calculation, so the available space is
an optimistic upper bound for any placement of the footprint on the board.
"""

import argparse
import json
from pathlib import Path
import runpy
import sys

from shapely.geometry import box
from shapely.ops import unary_union


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
pad_shape = runpy.run_path(str(ROOT / "scripts/inspect-copper.py"))["pad_shape"]


def measure(board):
    def records(kind):
        return (row for row in board if row["type"] == kind)

    driver, = (row for row in records("source_component") if row["name"] == "U_DRV")
    pins = {
        row["source_port_id"]: row for row in records("source_port")
        if row["source_component_id"] == driver["source_component_id"]
    }
    ports = {
        row["pcb_port_id"]: pins[row["source_port_id"]] for row in records("pcb_port")
        if row["source_port_id"] in pins
    }
    lands = [
        (ports[row["pcb_port_id"]], pad_shape(row)) for row in records("pcb_smtpad")
        if row.get("pcb_port_id") in ports
    ]
    (ep_pin, ep), = (item for item in lands if item[0]["name"] == "EP")
    ground = ep_pin["subcircuit_connectivity_map_key"]
    pcb, = records("pcb_board")
    clearance = pcb["min_trace_to_pad_edge_clearance"]
    width = 0.60
    drill = 0.30

    # Expand foreign lands by half the return width plus the board clearance.
    # Each remaining connected region can carry the return centreline.
    foreign_lands = unary_union([
        land for pin, land in lands if pin.get("subcircuit_connectivity_map_key") != ground
    ])
    half_x, half_y = pcb["width"] / 2, pcb["height"] / 2
    frame = box(-half_x, -half_y, half_x, half_y)

    def reachable_from_ep(trace_width):
        free = frame.difference(foreign_lands.buffer(clearance + trace_width / 2, quad_segs=128))
        areas = [free] if free.geom_type == "Polygon" else free.geoms
        ep_access = ep.buffer(trace_width / 2 - 1e-6)
        return unary_union([area for area in areas if area.intersection(ep_access).area > 1e-9])

    available = reachable_from_ep(width)
    # Find the width at which the perimeter lands close the final planar exit.
    # Ground pins are legal copper for this route. Other board copper is absent.
    escape_bracket = None
    if not available.intersects(frame.boundary):
        escape_low, escape_high = 0.0, width
        for _ in range(18):
            mid = (escape_low + escape_high) / 2
            if reachable_from_ep(mid).intersects(frame.boundary):
                escape_low = mid
            else:
                escape_high = mid
        escape_bracket = [escape_low, escape_high]

    def off_land_centres(radius):
        expanded = unary_union([land.buffer(radius, quad_segs=128) for _, land in lands])
        return available.difference(expanded)

    # Search for the largest disk that fits in the connected pocket.
    low, high = 0.0, width
    if off_land_centres(high).area > 1e-10:
        raise ValueError("Via window exceeds the search bracket for this footprint")
    for _ in range(24):
        mid = (low + high) / 2
        if off_land_centres(mid).area > 1e-10:
            low = mid
        else:
            high = mid

    return {
        "source": "U_DRV native top solder lands, including EP",
        "trace_width_mm": width,
        "different_net_clearance_mm": clearance,
        "drill_mm": drill,
        "reaches_board_edge": available.intersects(frame.boundary),
        "maximum_planar_exit_width_bracket_mm": escape_bracket,
        "best_centre_to_nearest_land_mm": round(low, 5),
        "best_drill_edge_to_land_mm": round(low - drill / 2, 5),
        "via_lands": [
            {
                "OD_mm": diameter,
                "nominal_annular_ring_mm": round((diameter - drill) / 2, 5),
                "best_land_edge_to_solder_land_mm": round(low - diameter / 2, 5),
                "available_full_land_centre_area_mm2": round(off_land_centres(diameter / 2).area, 7),
            }
            for diameter in [0.45, 0.50, 0.55, 0.60]
        ],
        "interpretation": (
            "Nominal optimistic bound from the driver footprint alone. Positive land gap measures "
            "geometric separation only. Fabricator drill registration, solder-mask registration, "
            "paste, assembly and thermal acceptance require review."
        ),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    result = measure(json.loads(args.board.read_text()))
    args.report.write_text(json.dumps(result, indent=2) + "\n")
