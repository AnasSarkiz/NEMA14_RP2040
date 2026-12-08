"""Verify and mark the four conditional via-in-pad positions on the trial drill origin."""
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
assert digest == cam["input_sha256"] == json.loads((here / "candidate.json").read_text())["trialBoardSha256"]
assert cam["through_via_plots"]["matched_drills"] == 156 and not cam["through_via_plots"]["errors"]
assert not cam["disconnected_reference_groups"] and not cam["terminal_shorted_net_groups"]
assert not cam["named_region_clearance_errors"] and len(cam["open_nets_by_terminal_island_count"]) == 30
assert not {"GND", "SLEEP"}.intersection(cam["open_nets_by_terminal_island_count"])
vias = [r for r in json.loads(args.board.read_text()) if r["type"] == "pcb_via"]
plated = ExcellonFile.open(args.plots / "drill-L1-L4.drl")
npth = ExcellonFile.open(args.plots / "drill_npth.drl")
circles = [(r.x, r.y) for r in plated.objects if isinstance(r, Flash)
           and r.unit == MM and math.isclose(r.tool.diameter, .30)]
assert len(circles) == len(vias) == 156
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

paste_primitives = [p for obj in GerberFile.open(args.plots / "F_Paste.gbr").objects for p in obj.to_primitives(MM)]
assert all(p.polarity_dark for p in paste_primitives)
paste = unary_union([paste_shape(p) for p in paste_primitives])
targets = []
for path in json.loads((here / "reservation.json").read_text())["return_corridors"]:
    for role, xy in zip(("shunt", "driver EP"), path["via_centers"], strict=True):
        hits = [v for v in vias if math.dist((v["x"],v["y"]), xy) < .000001]
        assert len(hits) == 1 and hits[0]["outer_diameter"] == .45
        v = hits[0]
        point = matches[v["pcb_via_id"]]
        drill_disc = Point(point).buffer(.15, quad_segs=256)
        pad_disc = Point(point).buffer(.225, quad_segs=256)
        targets.append({"source": path["source"], "role": role, "via": v["pcb_via_id"],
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
assert len(readback) == 4
for t, mark in zip(targets, readback):
    assert isinstance(mark, Flash) and mark.unit == MM and math.isclose(mark.aperture.diameter,.30)
    assert math.dist(t["plot_mm"], (mark.x,mark.y)) < 1e-9
    disc = Point(mark.x,mark.y).buffer(.15,quad_segs=128)
    assert sum(disc.intersects(drill_shape(h)) for h in plated.objects) == 1
    assert not any(disc.intersects(drill_shape(h)) for h in npth.objects)
    if t["role"] == "driver EP":
        assert t["pad_edge_to_paste_mm"] > .09
    else:
        # The shunt apertures print directly over both holes. A planar copper cap is required.
        assert t["pad_edge_to_paste_mm"] == 0
        assert math.isclose(t["fraction_of_drill_overlapped_by_paste"], 1, abs_tol=1e-6)
result = {"trial_sha256": digest, "matched_plated_vias": len(matches), "review_markers": targets,
          "marker_sha256": hashlib.sha256(marker.read_bytes()).hexdigest(), "manufacturing_qualified": False}
(args.output / "fill-readback.json").write_text(json.dumps(result, indent=2)+"\n")
print(json.dumps(result, indent=2))
