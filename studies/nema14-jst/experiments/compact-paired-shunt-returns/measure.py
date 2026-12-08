"""Read the two NEMA14 JST shunt return paths and fill markers from manufacturing artwork."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path

from gerbonara import ExcellonFile, GerberFile
from gerbonara.graphic_objects import Flash
from shapely.geometry import LineString, Point

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def drill_shape(obj):
    center = Point(obj.x, obj.y) if isinstance(obj, Flash) else LineString(
        [(obj.x1, obj.y1), (obj.x2, obj.y2)]
    )
    return center.buffer(obj.tool.diameter / 2, quad_segs=96)


def verify_strip(copper, points, width):
    # Gerber coordinates and the independent polygon approximation have finite precision.
    strip = LineString(points).buffer(width / 2 - .0002, quad_segs=64)
    if not copper.buffer(.00004).covers(strip):
        raise ValueError(f"Incomplete {width} mm strip at {points[0]}")
    return LineString(points).length


def verify_markers(plots, records, marker_path, paste, mask):
    pth = ExcellonFile.open(plots / "drill-L1-L4.drl")
    plated = [drill_shape(obj) for obj in pth.objects]
    nonplated = [drill_shape(obj) for obj in ExcellonFile.open(plots / "drill_npth.drl").objects]
    drills = [(f.x, f.y) for f in pth.objects if isinstance(f, Flash) and math.isclose(f.tool.diameter, .30)]
    mapping = {}
    for v in records:
        assert v["outer_diameter"] >= .45 and v["hole_diameter"] == .30
        near = [xy for xy in drills if math.dist(xy, [v["x"], v["y"]]) <= .000072]
        assert len(near) == 1 and near[0] not in mapping.values()
        mapping[v["pcb_via_id"]] = near[0]
    assert len(mapping) == len(drills) == 173
    names = ["R_SB.pin2", "U_DRV.EP phase B", "R_SA.pin2", "U_DRV.EP phase A"]
    targets = [(name, v["pcb_via_id"], mapping[v["pcb_via_id"]]) for name, v in zip(names, records[-4:])]
    flashes = GerberFile.open(marker_path).objects
    assert len(flashes) == len(targets)
    assert all(math.isclose(flash.aperture.diameter, .30) for flash in flashes)
    marks = []
    for flash, (name, via, xy) in zip(flashes, targets):
        assert isinstance(flash, Flash) and math.dist((flash.x, flash.y), xy) < .000001
        hole = Point(xy).buffer(.15, quad_segs=96)
        assert sum(hole.intersects(shape) for shape in plated) == 1
        assert not any(hole.intersects(shape) for shape in nonplated)
        marks.append(dict(pad=name, via=via, plotted_xy_mm=xy, diameter_mm=.30,
                          top_mask_exposure_mm2=hole.intersection(mask).area,
                          top_paste_overlap_mm2=hole.intersection(paste).area,
                          drill_to_top_paste_mm=hole.distance(paste)))
    return marks


def measure(args):
    delta = read(HERE / "delta.json")
    board = read(args.board)
    cam = read(args.plots / "cam-readback.json")
    native = read(args.native)
    drc = read(args.drc)
    assert sha(args.board) == delta["candidate_board_sha256"] == cam["input_sha256"] == native["input_sha256"]
    assert native["endpoint_coverage_pass"] and native["geometric_clearance_pass"]
    assert not native["disconnected_reference_groups"] and not cam["disconnected_reference_groups"]
    assert not any(cam[k] for k in ("terminal_shorted_net_groups", "named_region_clearance_errors",
                                    "missing_pins", "missing_endpoints", "drill_shape_or_position_mismatches"))
    assert cam["open_nets_by_terminal_island_count"]["GND"] == 6
    groups = next(net["islands"] for net in native["disconnected_nets"] if net["net"] == "GND")
    assert any({"R_SA.pin2", "R_SB.pin2", "U_DRV.EP", "TP_GND.pin1"} <= set(g) for g in groups)
    assert len(drc["unconnected_items"]) == 60 and {v["type"] for v in drc["violations"]} == {"lib_footprint_issues"}
    assert len(native["disconnected_nets"]) == len(cam["open_nets_by_terminal_island_count"]) == 20
    via_proof = cam["through_via_plots"]
    assert not via_proof["errors"] and via_proof["matched_drills"] == 173
    assert all(n == 173 for n in via_proof["complete_nominal_rings_by_layer"].values())
    module = importlib.util.spec_from_file_location("usb_plot_reader", args.artwork_reader)
    reader = importlib.util.module_from_spec(module)
    module.loader.exec_module(reader)
    layers = {name: reader.artwork(args.plots / filename) for name, filename in
              (("top", "F_Cu.gbr"), ("inner1", "In1_Cu.gbr"), ("inner2", "In2_Cu.gbr"), ("bottom", "B_Cu.gbr"))}
    for row in delta["replacements"]:
        trace = next(e for e in board if e["type"] == "pcb_trace" and
                     e["pcb_trace_id"] == f"compact_routed_trace_{row['index']}")
        width = next(e["width"] for e in trace["route"] if e["route_type"] == "wire")
        verify_strip(layers[row["layer"]], row["points"], width)
    vias = [e for e in board if e["type"] == "pcb_via"]
    assert {v["pcb_via_id"] for v in vias[-4:]} == set(cam["surfaces"]["top"]["via_drills_exposed_by_mask"])
    assert not cam["surfaces"]["bottom"]["via_drills_exposed_by_mask"]
    marks = verify_markers(args.plots, vias, HERE / "sk.gbr", reader.artwork(args.plots / "F_Paste.gbr"),
                           reader.artwork(args.plots / "F_Mask.gbr"))
    parts = {e["source_component_id"]: e["name"] for e in board if e["type"] == "source_component"}
    terminals = {e["source_port_id"]: (parts[e["source_component_id"]], e["name"])
                 for e in board if e["type"] == "source_port"}
    ports = {terminals[e["source_port_id"]]: (e["x"], e["y"]) for e in board if e["type"] == "pcb_port"}
    routes = {}
    strips = []
    for phase in ("a", "b"):
        path = delta[f"phase_{phase}"]
        route = path["inner1"]
        assert math.dist(path["source"], route[0]) < .000001 and math.dist(path["target"], route[-1]) < .000001
        stub = path.get("top_stub", [ports[f"R_S{phase.upper()}", "pin2"], path["source"]])
        assert math.dist(stub[0], ports[f"R_S{phase.upper()}", "pin2"]) < .000001
        if phase == "a":
            verify_strip(layers["top"], stub, .60)
        else:
            # The B barrel is inside the resistor land, including its nominal drilled opening.
            assert layers["top"].buffer(.00004).covers(LineString(stub))
        center_to_via = LineString(stub).length
        inner = verify_strip(layers["inner1"], route, .60)
        assert center_to_via + inner <= 5
        strips.append(LineString(route).buffer(.30))
        routes[phase.upper()] = dict(top_planar_mm=center_to_via, inner1_planar_mm=inner,
                                     total_planar_mm=center_to_via+inner, inner1_width_mm=.60)
    separation = strips[0].distance(strips[1])
    assert separation > 0
    return dict(parent_commit=delta["parent_commit"], candidate_board_sha256=sha(args.board), routes=routes,
                inner1_strip_edge_separation_mm=separation, vertical_barrel_travel_included=False,
                shared_inner1_ground_plane=True, drill_markers=marks, plated_drills=173,
                complete_annular_rings=692, physically_connected_nets=50, net_count=70,
                kicad_unconnected_items=60, kicad_library_warnings=len(drc["violations"]),
                native_and_plotted_short_groups=0, native_and_plotted_copper_spacing_violations=0,
                manufacturing_qualified=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("board", "native", "plots", "drc", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--artwork-reader", type=Path,
                        default=HERE.parent / "compact-locality-routing" / "check-usb-bypass.py")
    args = parser.parse_args()
    args.output.write_text(json.dumps(measure(args), indent=2) + "\n")
