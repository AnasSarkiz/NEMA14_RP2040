"""Project routed USB wires onto physically connected, drilled inner ground copper."""
from shapely.geometry import GeometryCollection, LineString
from shapely.ops import unary_union


def measure_usb_reference(traces, net_names, ground_regions):
    grounded = {layer: unary_union(regions) for layer, regions in ground_regions.items()}
    adjacent = {"top": "inner1", "bottom": "inner2"}
    measurements = []
    for trace in traces:
        net = net_names.get(trace.get("subcircuit_connectivity_map_key"))
        if net not in {"USB_DP", "USB_DM", "MCU_DP", "MCU_DM"}:
            continue
        route = trace["route"]
        for segment, (a, b) in enumerate(zip(route, route[1:])):
            if a["route_type"] != "wire" or b["route_type"] != "wire" or a["layer"] != b["layer"]:
                continue
            line = LineString([(a["x"], a["y"]), (b["x"], b["y"])])
            if line.length == 0:
                continue
            reference = adjacent.get(a["layer"])
            copper = grounded.get(reference, GeometryCollection())
            width = max(a["width"], b["width"])
            uncovered = line.buffer(width / 2, quad_segs=128).difference(copper).area
            measurements.append({
                "trace": trace["pcb_trace_id"], "segment": segment, "net": net,
                "layer": a["layer"], "reference_layer": reference,
                "length_mm": line.length,
                "unsupported_centerline_mm": line.difference(copper).length,
                "unsupported_area_mm2": uncovered,
                "full_width_covered": reference is not None and uncovered <= 1e-7,
            })
    count = sum(row["full_width_covered"] for row in measurements)
    return {
        "method": "Projection onto drilled Gerber regions assigned exclusively to GND through the plated-hole graph, including connector holes. Internal signal layers have no specified reference. Length sums individual segments, including connector branches.",
        "segments": len(measurements), "fully_covered_segments": count,
        "full_width_coverage_pass": bool(measurements) and count == len(measurements),
        "total_centerline_mm": sum(row["length_mm"] for row in measurements),
        "unsupported_centerline_mm": sum(row["unsupported_centerline_mm"] for row in measurements),
        "differential_impedance_verified": False, "measurements": measurements,
    }
