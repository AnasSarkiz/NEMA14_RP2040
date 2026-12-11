"""Check the trial drawings against the compact board’s verified manufacturing plots."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import warnings
from collections import Counter
from itertools import groupby
from gerbonara import ExcellonFile, GerberFile
from gerbonara.utils import MM
from shapely.geometry import GeometryCollection, LineString, Point, Polygon, box
from shapely.ops import clip_by_rect, unary_union
from shapely.strtree import STRtree

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("plots", type=Path)
parser.add_argument("control_report", type=Path)
parser.add_argument("verified_plots", type=Path, help="Original CAM readback directory for this board")
parser.add_argument("study", type=Path, help="Study directory containing the protected logo and probe routes")
args = parser.parse_args()
locators = json.loads((args.plots / "locations.json").read_bytes())
old = json.loads(args.control_report.read_bytes())
assert old["input_sha256"] == locators["board_sha256"]
names = {p.name for p in (args.plots / "control").iterdir()}
assert names == {p.name for p in (args.plots / "trial").iterdir()}
date = rb"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]+Z"
changed = []
for name in sorted(names):
    control, trial = (re.sub(date, b"<timestamp>", (args.plots / kind / name).read_bytes())
                      for kind in ("control", "trial"))
    verified = re.sub(date, b"<timestamp>", (args.verified_plots / name).read_bytes())
    assert control == verified, name
    if control != trial:
        changed.append(name)
assert changed == ["B_Fab.gbr", "B_SilkScreen.gbr"], changed
# Extract the added positive vector strokes on the assembly layer. Gerber
# polarity and ordered draw objects must preserve every control graphic.
def fabrication_strokes(side):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        gerber = GerberFile.open(args.plots / side / "B_Fab.gbr")
    return [p for obj in gerber.objects for p in obj.to_primitives(MM)]
def stroke_key(p):
    return (p.__class__.__name__, repr(p))
control_strokes = Counter(map(stroke_key, fabrication_strokes("control")))
trial_strokes = fabrication_strokes("trial")
assert not control_strokes - Counter(map(stroke_key, trial_strokes))
added = []
for primitive in trial_strokes:
    key = stroke_key(primitive)
    if control_strokes[key]:
        control_strokes[key] -= 1
        continue
    assert primitive.__class__.__name__ == "Line" and primitive.polarity_dark
    added.append(LineString([(primitive.x1, primitive.y1), (primitive.x2, primitive.y2)]).buffer(primitive.width / 2))
geometry = unary_union(added)
windows = []
for row in locators["locations"]:
    x, y, key = row["x"], row["y"], row["key"]
    for window in (box(x - .6, y - .6, x + .6, y + .6),
                   box(18, 9 - 2 * key - .8, 36, 9 - 2 * key + .8)):
        assert geometry.intersection(window).area > .01, (row, window.bounds)
        windows.append(window)
assert geometry.difference(unary_union(windows)).area < 1e-6
def region(primitive):
    kind = type(primitive).__name__
    if kind == "Circle":
        return Point(primitive.x, primitive.y).buffer(primitive.r, quad_segs=128)
    if kind == "Line":
        return LineString([(primitive.x1, primitive.y1), (primitive.x2, primitive.y2)]).buffer(primitive.width / 2, quad_segs=128)
    if kind == "Rectangle" and abs(primitive.rotation) < 1e-12:
        return box(primitive.x - primitive.w / 2, primitive.y - primitive.h / 2,
                   primitive.x + primitive.w / 2, primitive.y + primitive.h / 2)
    if kind == "ArcPoly":
        edges = primitive.approximate_arcs(max_error=.0001) if any(primitive.arc_centers) else primitive
        return Polygon(edges.outline)
    raise ValueError(kind)


class Plot:
    def __init__(self, directory, filename):
        reader = ExcellonFile if filename.endswith(".drl") else GerberFile
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            data = reader.open(directory / filename)
        self.strokes = [p for obj in data.objects for p in obj.to_primitives(MM)]
        envelopes = []
        for p in self.strokes:
            (x0, y0), (x1, y1) = p.bounding_box()
            envelopes.append(box(x0, y0, x1, y1))
        self.index = STRtree(envelopes)
        self.bounds = (min(e.bounds[0] for e in envelopes), min(e.bounds[1] for e in envelopes),
                       max(e.bounds[2] for e in envelopes), max(e.bounds[3] for e in envelopes))

    def window(self, tile):
        result = GeometryCollection()
        # Preserve the Gerber draw/clear order inside every tile.
        indices = sorted(self.index.query(tile))
        strokes = (self.strokes[i] for i in indices)
        for dark, batch in groupby(strokes, key=lambda p: p.polarity_dark):
            polygons = unary_union([clip_by_rect(region(p), *tile.bounds) for p in batch])
            result = result.union(polygons) if dark else result.difference(polygons)
        return result


control = args.plots / "control"
trial = args.plots / "trial"
outline = box(*old["outline_centerline_bounds_mm"])
mask = Plot(control, "B_Mask.gbr")
copper = Plot(control, "B_Cu.gbr")
drills = [Plot(control, name) for name in sorted(names) if name.endswith(".drl")]
legends = {d.name: Plot(d, "B_SilkScreen.gbr") for d in (control, trial)}
figures = {name: {"ink_over_exposed_copper_mm2": 0., "ink_outside_outline_mm2": 0.} for name in legends}
x0,y0,x1,y1 = unary_union([box(*plot.bounds) for plot in legends.values()]).bounds
for x in range(math.floor(x0), math.ceil(x1), 2):
    for y in range(math.floor(y0), math.ceil(y1), 2):
        tile = box(x, y, x + 2, y + 2)
        openings = mask.window(tile)
        exposed = openings
        if not openings.is_empty:
            exposed = openings.intersection(copper.window(tile)).intersection(outline)
            for drill in drills:
                exposed = exposed.difference(drill.window(tile))
        if exposed.is_empty and outline.covers(tile):
            continue
        for name, plot in legends.items():
            ink = plot.window(tile)
            figures[name]["ink_over_exposed_copper_mm2"] += exposed.intersection(ink).area
            figures[name]["ink_outside_outline_mm2"] += ink.difference(outline).area
figures = {name: {key: round(value, 6) for key, value in row.items()} for name, row in figures.items()}
source = args.study / "src/compact"
probes = json.loads((source / "bottom-probe-labels.json").read_bytes())
logo = json.loads((source / "bottom-logo.json").read_bytes())
for graphic in [*probes, logo]:
    shape = unary_union([LineString(path).buffer(graphic["stroke_width_mm"] / 2, quad_segs=64)
                         for path in graphic["routes"]])
    tile = shape.envelope.buffer(.01).envelope
    for plot in legends.values():
        assert shape.intersection(plot.window(tile)).area / shape.area >= .99999
    assert shape.intersection(mask.window(tile)).area < .000001 and shape.difference(outline).area < .000001
baseline = old["silkscreen_coverage"]["bottom"]
assert all(abs(baseline[k] - value) <= .000001 for k, value in figures["control"].items())
assert all(value == 0 for value in figures["trial"].values())
result = {
    **locators, "candidate_sha256": hashlib.sha256((args.plots / "trial.circuit.json").read_bytes()).hexdigest(),
    "changed_plots": changed, "plotted_locator_and_index_pairs": len(locators["locations"]),
    "timestamp_normalized_identical_plots": sorted(names - set(changed)),
    "underside_before": {**figures["control"], "affected_lands": len(baseline["affected_lands"])},
    "underside_after": {**figures["trial"], "affected_lands": 0},
    "unchanged_top_affected_lands": len(old["silkscreen_coverage"]["top"]["affected_lands"]),
    "protected_underside_marks_verified": [*baseline["protected_marks"]],
    "unchanged_copper_control": {"terminal_nets": old["terminal_net_count"],
                                 "open_nets": old["open_nets_by_terminal_island_count"],
                                 "shorts": old["terminal_shorted_net_groups"]},
    "used_in_default_board": False,
}
print(json.dumps(result, indent=2))
