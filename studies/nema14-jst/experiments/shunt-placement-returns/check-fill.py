"""Verify and mark the conditional fill positions on the trial drill origin."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from gerbonara import ExcellonFile, GerberFile
from gerbonara.graphic_objects import Flash
from gerbonara.utils import MM
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union

cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument("board", type=Path)
cli.add_argument("plots", type=Path)
cli.add_argument("output", type=Path)
args = cli.parse_args()
here = Path(__file__).resolve().parent
digest = hashlib.sha256(args.board.read_bytes()).hexdigest()
cam = json.loads((args.plots / "cam-readback.json").read_text())
primary = json.loads((here / "candidate.json").read_text())["trialBoardSha256"]
alternative = json.loads((here / "four-fill/delta.json").read_text())["trialBoardSha256"]
pickoffs = json.loads((here / "phase-b-pickoffs/delta.json").read_text())["trialBoardSha256"]
power = json.loads((here / "phase-b-power/delta.json").read_text())["trialBoardSha256"]
assert digest == cam["input_sha256"] and digest in (primary, alternative, pickoffs, power)
five_fill = digest != alternative
via_count = {primary: 160, alternative: 158, pickoffs: 164, power: 168}[digest]
assert cam["through_via_plots"]["matched_drills"] == via_count and not cam["through_via_plots"]["errors"]
assert not cam["disconnected_reference_groups"] and not cam["terminal_shorted_net_groups"]
assert not cam["named_region_clearance_errors"]
open_nets = set(cam["open_nets_by_terminal_island_count"])
assert len(open_nets) == {primary: 28, alternative: 29, pickoffs: 28, power: 27}[digest]
assert not {"GND", "SLEEP", "SENSE2"}.intersection(open_nets)
assert ("SENSE1" in open_nets) == (not five_fill)
board = json.loads(args.board.read_bytes())
vias = [r for r in board if r["type"] == "pcb_via"]
plated = ExcellonFile.open(args.plots / "drill-L1-L4.drl")
npth = ExcellonFile.open(args.plots / "drill_npth.drl")
circles = [(r.x, r.y) for r in plated.objects if isinstance(r, Flash)
           and r.unit == MM and math.isclose(r.tool.diameter, .30)]
assert len(circles) == len(vias) == via_count
matches = {}
for v in vias:
    assert v["hole_diameter"] == .30 and v["outer_diameter"] >= .45
    hits = [q for q in circles if math.dist((v["x"], v["y"]), q) <= .000072]
    assert len(hits) == 1 and hits[0] not in matches.values()
    matches[v["pcb_via_id"]] = hits[0]

def drill_shape(hole):
    assert hole.unit == MM
    center = Point(hole.x, hole.y) if isinstance(hole, Flash) else LineString([(hole.x1,hole.y1), (hole.x2,hole.y2)])
    return center.buffer(hole.tool.diameter / 2, quad_segs=128)

def paste_shape(p):
    kind = type(p).__name__
    if kind == "Circle":
        return Point(p.x, p.y).buffer(p.r, quad_segs=128)
    if kind == "Rectangle" and abs(p.rotation) < 1e-12:
        return box(p.x-p.w/2, p.y-p.h/2, p.x+p.w/2, p.y+p.h/2)
    if kind == "Line":
        return LineString([(p.x1,p.y1),(p.x2,p.y2)]).buffer(p.width/2, quad_segs=128)
    if kind == "ArcPoly":
        outline = p.approximate_arcs(max_error=.0001).outline if any(p.arc_centers) else p.outline
        return Polygon(outline)
    raise ValueError(kind)

def openings(filename):
    shapes = [primitive for obj in GerberFile.open(args.plots / filename).objects
              for primitive in obj.to_primitives(MM)]
    assert all(primitive.polarity_dark for primitive in shapes)
    return unary_union([paste_shape(primitive) for primitive in shapes])


paste = openings("F_Paste.gbr")
front_mask = openings("F_Mask.gbr")
back_mask = openings("B_Mask.gbr")
targets = []
sites = []
for path in json.loads((here / "reservation.json").read_text())["return_corridors"]:
    for role, xy in zip(("shunt", "driver EP"), path["via_centers"], strict=True):
        sites.append((path["source"], role, xy))
if five_fill:
    # Coordinate from the validated inner2 connection to the driver SENSE1 lead.
    sites.append(("U_DRV.SENSE1", "driver lead toe", [6.485633, -7.75180542]))
for source, role, xy in sites:
    hits = [v for v in vias if math.dist((v["x"],v["y"]), xy) < .000001]
    assert len(hits) == 1 and hits[0]["outer_diameter"] == .45
    v = hits[0]
    point = matches[v["pcb_via_id"]]
    drill_disc = Point(point).buffer(.15, quad_segs=256)
    pad_disc = Point(point).buffer(.225, quad_segs=256)
    targets.append({"source": source, "role": role, "via": v["pcb_via_id"],
                    "native_mm": xy, "plot_mm": point,
                    "hole_edge_to_paste_mm": drill_disc.distance(paste),
                    "pad_edge_to_paste_mm": pad_disc.distance(paste),
                    "fraction_of_drill_overlapped_by_paste": drill_disc.intersection(paste).area / drill_disc.area})
assert {t["via"] for t in targets} == set(cam["surfaces"]["top"]["via_drills_exposed_by_mask"])
assert not cam["surfaces"]["bottom"]["via_drills_exposed_by_mask"]
args.output.mkdir(parents=True, exist_ok=True)
marker = args.output / "sk.gbr"
flashes = "".join(f"X{round(t['plot_mm'][0]*1e6)}Y{round(t['plot_mm'][1]*1e6)}D03*\n" for t in targets)
marker.write_text("G04 REVIEW ONLY - NEMA14 JST conditional driver return fill*\n"
                  "%FSLAX46Y46*%\n%MOMM*%\n%TF.SameCoordinates,Original*%\n"
                  "%TF.FileFunction,Other,SelectiveViaFill*%\n%LPD*%\n%ADD10C,0.300000*%\nD10*\n"+flashes+"M02*\n")
readback = GerberFile.open(marker).objects
assert len(readback) == len(sites)
for t, mark in zip(targets, readback):
    assert isinstance(mark, Flash) and mark.unit == MM and math.isclose(mark.aperture.diameter,.30)
    assert math.dist(t["plot_mm"], (mark.x,mark.y)) < 1e-9
    disc = Point(mark.x,mark.y).buffer(.15,quad_segs=128)
    assert sum(disc.intersects(drill_shape(h)) for h in plated.objects) == 1
    assert not any(disc.intersects(drill_shape(h)) for h in npth.objects)
    if t["role"] == "driver EP":
        assert t["pad_edge_to_paste_mm"] > .09
    elif t["role"] == "driver lead toe":
        assert .119 < t["fraction_of_drill_overlapped_by_paste"] < .120
    else:
        # The shunt apertures print directly over both holes. A planar copper cap is required.
        assert t["pad_edge_to_paste_mm"] == 0
        assert math.isclose(t["fraction_of_drill_overlapped_by_paste"], 1, abs_tol=1e-6)
net_names = {r["subcircuit_connectivity_map_key"]: r["name"] for r in board if r["type"] == "source_net"}
sense_names = {"SENSE1", "SENSE2"} if five_fill else {"SENSE2"}
source_names = {r["source_component_id"]: r["name"] for r in board if r["type"] == "source_component"}
pcb_names = {r["pcb_component_id"]: source_names[r["source_component_id"]] for r in board if r["type"] == "pcb_component"}
connectors = {
    pcb_names[r["pcb_component_id"]]: Polygon([(v["x"], v["y"]) for v in r["outline"]])
    for r in board if r["type"] == "pcb_courtyard_outline" and pcb_names[r["pcb_component_id"]] in {"J_MOTOR", "J_PD", "J_DATA"}
}
assert set(connectors) == {"J_MOTOR", "J_PD", "J_DATA"}
sense_vias = []
for via in vias:
    net = net_names[via["subcircuit_connectivity_map_key"]]
    if net not in sense_names:
        continue
    via_id = via["pcb_via_id"]
    point = matches[via_id]
    hole = Point(point).buffer(.15, quad_segs=256)
    entry = {"net": net, "id": via_id, "native_mm": [via["x"], via["y"]], "drill_mm": point}
    via_pad = Point(via["x"], via["y"]).buffer(via["outer_diameter"] / 2, quad_segs=256)
    gap, closest = min((via_pad.distance(polygon), name) for name, polygon in connectors.items())
    assert gap >= .15
    entry.update(nearest_connector=closest, pad_to_connector_courtyard_mm=gap)
    for name, geometry in (("top_mask_opening", front_mask), ("bottom_mask_opening", back_mask), ("top_paste", paste)):
        entry[name + "_distance_mm"] = hole.distance(geometry)
        entry[name + "_fraction"] = hole.intersection(geometry).area / hole.area
    assert entry["bottom_mask_opening_distance_mm"] > 0
    if via_id in {t["via"] for t in targets}:
        assert .119 < entry["top_paste_fraction"] < .120 and .119 < entry["top_mask_opening_fraction"] < .120
    else:
        assert entry["top_paste_distance_mm"] > .10 and entry["top_mask_opening_distance_mm"] > .10
    sense_vias.append(entry)
assert len(sense_vias) == 2 * len(sense_names)
traces = []
for track in (r for r in board if r["type"] == "pcb_trace"):
    net = net_names.get(track.get("subcircuit_connectivity_map_key"))
    if net not in sense_names:
        continue
    route = track["route"]
    layer, = {p["layer"] for p in route}
    width, = {p["width"] for p in route}
    length = LineString([(p["x"], p["y"]) for p in route]).length
    traces.append({"net": net, "layer": layer, "width_mm": width, "length_mm": length})
for net in sense_names:
    runs = [t for t in traces if t["net"] == net]
    assert len(runs) == 3
    assert {t["width_mm"] for t in runs if t["layer"] == "top"} == {.28, .45}
    trunk, = [t for t in runs if t["layer"] == "inner2"]
    assert trunk["width_mm"] == (.60 if net == "SENSE1" else .45)
    assert sum(t["length_mm"] for t in runs) < 4
sense_report = {"native_sha256": digest, "vias": sense_vias, "traces": traces}
(args.output / "sense-vias.json").write_text(json.dumps(sense_report, indent=2) + "\n")
result = {"trial_sha256": digest, "matched_plated_vias": len(matches), "review_markers": targets,
          "marker_sha256": hashlib.sha256(marker.read_bytes()).hexdigest(), "manufacturing_qualified": False}
(args.output / "fill-readback.json").write_text(json.dumps(result, indent=2)+"\n")
print(json.dumps(result, indent=2))
