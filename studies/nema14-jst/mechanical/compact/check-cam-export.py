"""Read the compact Gerber/Excellon plots geometrically. Run from the study root."""

import argparse
import collections
import hashlib
import importlib.metadata
import itertools
import json
import re
import runpy
import subprocess
import sys
import warnings
from pathlib import Path

from gerbonara import ExcellonFile, GerberFile
from gerbonara.utils import MM
from shapely import prepare
from shapely.geometry import GeometryCollection, LineString, Point, Polygon, box
from shapely.ops import clip_by_rect, polygonize, unary_union
from shapely.strtree import STRtree

from stencil_geometry import mask_and_stencil
from via_plot_geometry import required_copper
from usb_plot_reference import measure_usb_reference

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "output_directory",
    type=Path,
    help="New empty directory for review-only plots and their electrical report",
)
parser.add_argument("--report-only", action="store_true", help="Write the measured release result for the separate CI release job")
parser.add_argument("--require-clean-silkscreen", action="store_true", help="Reject ink on exposed lands or outside the board, including in report mode")
parser.add_argument("--preserve-joins", type=Path, help="Fail if plotted copper disconnects a reference terminal group")
parser.add_argument("--board", type=Path, default=Path("mechanical/compact/board.circuit.json"),
                    help="Freshly built compact Circuit JSON to plot and measure")
parser.add_argument(
    "--measure-single-sided-power", action="store_true",
    help="Measure plotted widths on the compact board's RP2040 core supply and buck surface connections",
)
parser.add_argument("--probe-labels", type=Path, help="Check a routing trial's relocated bottom probe legend against the probe pads")
args = parser.parse_args()
plot_dir = args.output_directory.resolve()
plot_dir.mkdir(parents=True, exist_ok=False)
source = args.board
sys.path.insert(0, str(Path("scripts").resolve()))
native_checks = runpy.run_path("scripts/inspect-copper.py")
pad_shape = native_checks["pad_shape"]
from routing_geometry import resolve_copper_nets, disconnected_reference_groups

board = resolve_copper_nets(json.loads(source.read_bytes()))
export_js = """
import {convertCircuitJsonToGerberFiles} from "circuit-json-to-gerber"
const [source, directory] = process.argv.slice(-2)
const output = convertCircuitJsonToGerberFiles(await Bun.file(source).json(), { flip_y_axis: false })
for (const [name, content] of Object.entries(output)) await Bun.write(directory + "/" + name, content)
"""
subprocess.run(
    ["bun", "-e", export_js, str(source.resolve()), str(plot_dir)], check=True
)


def rows(kind):
    return [r for r in board if r["type"] == kind]


def geometry(p):
    kind = type(p).__name__
    if kind == "Circle":
        return Point(p.x, p.y).buffer(p.r, quad_segs=128)
    if kind == "Line":
        return LineString([(p.x1, p.y1), (p.x2, p.y2)]).buffer(
            p.width / 2, quad_segs=128
        )
    if kind == "Rectangle" and abs(p.rotation) < 1e-12:
        return box(p.x - p.w / 2, p.y - p.h / 2, p.x + p.w / 2, p.y + p.h / 2)
    if kind == "ArcPoly":
        outline = (
            p.approximate_arcs(max_error=0.0001).outline
            if any(p.arc_centers)
            else p.outline
        )
        return Polygon(outline)
    raise ValueError(f"Unsupported plot primitive {kind}")


def plot(name, drill=False):
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        f = (ExcellonFile if drill else GerberFile).open(plot_dir / name)
        ps = [
            (p.polarity_dark, geometry(p))
            for o in f.objects
            for p in o.to_primitives(MM)
        ]
    return (
        f,
        ps,
        sorted({re.sub(r"^.*?:[0-9]+ [^:]+: ", "", str(w.message)) for w in ws}),
    )


def compose(ps):
    g = GeometryCollection()
    for dark, group in itertools.groupby(ps, key=lambda x: x[0]):
        batch = unary_union([p for _, p in group])
        g = g.union(batch) if dark else g.difference(batch)
    return g


sources = {r["source_component_id"]: r["name"] for r in rows("source_component")}
sp = {r["source_port_id"]: r for r in rows("source_port")}
pp = {r["pcb_port_id"]: sp[r["source_port_id"]] for r in rows("pcb_port")}
net_names = {
    r["subcircuit_connectivity_map_key"]: r["name"] for r in rows("source_net")
}
layers = ["top", "inner1", "inner2", "bottom"]
plots = dict(zip(layers, ["F_Cu.gbr", "In1_Cu.gbr", "In2_Cu.gbr", "B_Cu.gbr"]))
warn = {}
drill_polys = {}
drill_counts = {}
drill_file = {"plated": "drill-L1-L4.drl", "nonplated": "drill_npth.drl"}
for key, name in drill_file.items():
    f, ps, warn[name] = plot(name, True)
    drill_counts[key] = dict(collections.Counter(type(o).__name__ for o in f.objects))
    drill_polys[key] = compose(ps)
drills = {
    k: list(g.geoms) if g.geom_type == "MultiPolygon" else [g]
    for k, g in drill_polys.items()
}
drill_errors = []
matched_via_drills = {}
for key, expected in [
    ("plated", rows("pcb_via") + rows("pcb_plated_hole")),
    ("nonplated", rows("pcb_hole")),
]:
    remaining = set(range(len(drills[key])))
    for e in expected:
        shape = pad_shape(e, True)
        matches = [
            i for i in remaining if shape.hausdorff_distance(drills[key][i]) < 0.001
        ]
        if len(matches) == 1:
            remaining.remove(matches[0])
            if e["type"] == "pcb_via":
                matched_via_drills[e["pcb_via_id"]] = drills[key][matches[0]]
        else:
            drill_errors.append(e[e["type"] + "_id"])
    if remaining:
        drill_errors.append(f"{len(remaining)} unexpected {key} holes")
all_holes = unary_union(list(drill_polys.values()))
via_rings = {}
via_plot_errors = []
for via in rows("pcb_via"):
    via_id = via["pcb_via_id"]
    try:
        via_rings[via_id] = required_copper(via, matched_via_drills.get(via_id))
    except ValueError as error:
        via_plot_errors.append({"via": via_id, "reason": str(error)})
ring_matches = {}
regions = []
indexes = {}
offset = {}
surface_copper = {}
for layer, name in plots.items():
    _, ps, warn[name] = plot(name)
    g = compose(ps).difference(all_holes)
    prepare(g)
    missing_rings = [via_id for via_id, ring in via_rings.items() if not g.covers(ring)]
    ring_matches[layer] = len(via_rings) - len(missing_rings)
    via_plot_errors.extend(
        {"via": via_id, "layer": layer, "reason": "Incomplete plotted copper ring"}
        for via_id in missing_rings
    )
    if layer in ("top", "bottom"):
        surface_copper[layer] = g
    components = list(g.geoms) if g.geom_type == "MultiPolygon" else [g]
    offset[layer] = len(regions)
    regions.extend(components)
    indexes[layer] = STRtree(components)
parents = list(range(len(regions)))


def root(i):
    while parents[i] != i:
        parents[i] = parents[parents[i]]
        i = parents[i]
    return i


def near(layer, g):
    return [
        offset[layer] + int(i) for i in indexes[layer].query(g, predicate="intersects")
    ]


for hole in drills["plated"]:
    # Registration precision of the plotted drill endpoints is 0.001 mm.
    collar = hole.buffer(0.001).difference(hole)
    hits = [
        i
        for layer in layers
        for i in near(layer, collar)
        if clip_by_rect(regions[i], *collar.bounds).intersection(collar).area > 1e-7
    ]
    for i in hits[1:]:
        parents[root(i)] = root(hits[0])
assigned = collections.defaultdict(set)
groups = collections.defaultdict(set)
terminals_by_island = collections.defaultdict(lambda: collections.defaultdict(set))
seen_ports = set()
absent = []
split = []
land_loss = []
isolated_lands = collections.defaultdict(list)
isolated_pin_ids = collections.defaultdict(set)
isolated_pad_errors = []
for p in rows("pcb_smtpad") + rows("pcb_plated_hole"):
    src = pp.get(p.get("pcb_port_id"), {})
    name = net_names.get(src.get("subcircuit_connectivity_map_key"))
    ref = sources.get(src.get("source_component_id"), "?") + "." + src.get("name", "?")
    shape = pad_shape(p).difference(all_holes)
    hits = set()
    for l in p.get("layers", [p.get("layer", "top")]):
        overlap = [
            (i, clip_by_rect(regions[i], *shape.bounds).intersection(shape).area)
            for i in near(l, shape)
        ]
        frac = sum(a for _, a in overlap) / shape.area
        if frac < 0.99:
            land_loss.append(
                {"pin": ref, "net": name, "layer": l, "fraction": round(frac, 6)}
            )
        for i, area in overlap:
            if area <= 0.0001:
                continue
            hits.add(root(i))
            if not name:
                isolated_lands[i].append((ref, shape))
                isolated_pin_ids[root(i)].add(p.get("pcb_port_id"))
    if not name:
        if not src.get("do_not_connect") or len(hits) != 1:
            isolated_pad_errors.append({"pin": ref, "reason": "expected one isolated no-connect land"})
        continue
    if hits:
        seen_ports.add(p["pcb_port_id"])
    else:
        absent.append(ref)
    if len(hits) > 1:
        split.append(ref)
    for i in hits:
        assigned[i].add(name)
        groups[name].add(i)
        terminals_by_island[name][i].add(ref)
shorts = [sorted(s) for s in assigned.values() if len(s) > 1]
opens = {k: len(v) for k, v in groups.items() if len(v) > 1}


def surface_pad_neck(net, first_pin, second_pin):
    """Measure the narrowest continuous copper passage between two SMT land centers."""
    centers = {}
    for pad in rows("pcb_smtpad"):
        port = pp.get(pad.get("pcb_port_id"), {})
        ref = sources.get(port.get("source_component_id"), "") + "." + port.get("name", "")
        if ref in (first_pin, second_pin) and net_names.get(port.get("subcircuit_connectivity_map_key")) == net:
            centers[ref] = (pad["layer"], pad_shape(pad).centroid)
    result = {"net": net, "pins": [first_pin, second_pin], "same_layer_width_mm": None}
    if len(centers) != 2:
        return result
    layer, first = centers[first_pin]
    other_layer, second = centers[second_pin]
    if layer != other_layer:
        return result
    common = set(near(layer, first)).intersection(near(layer, second))
    if not common:
        return result
    land_region = regions[common.pop()]
    # Eroding composed artwork avoids artificial seams between Gerber draws and flashes.
    # The diameter of the largest disk that can follow the connection is twice this radius.
    low, high = 0.0, min(land_region.boundary.distance(p) for p in (first, second))
    for _ in range(20):
        radius = (low + high) / 2
        shrunk = land_region.buffer(-radius, quad_segs=64)
        pieces = getattr(shrunk, "geoms", (shrunk,))
        if any(piece.covers(first) and piece.covers(second) for piece in pieces):
            low = radius
        else:
            high = radius
    result.update(layer=layer, same_layer_width_mm=round(2 * low, 6))
    return result


def protected_bottom_marks(ink, mask, outline, footprints):
    compact_source = Path("src/compact")
    labels = json.loads((compact_source / "bottom-probe-labels.json").read_text())
    probe_pads = {}
    if args.probe_labels:
        trial_labels = json.loads(args.probe_labels.read_bytes())
        def identities(marks):
            return sorted((m["name"], m["net"], m["label"], m["layer"]) for m in marks)
        if identities(trial_labels) != identities(labels):
            raise ValueError("Relocated probe marks must retain every original name, net, label and layer")
        labels = trial_labels
        names = {m["name"] for m in labels}
        for pad in rows("pcb_smtpad"):
            name = footprints.get(pad["pcb_component_id"])
            if name in names and pad["layer"] == "bottom":
                if name in probe_pads:
                    raise ValueError(f"Multiple bottom pads for {name}")
                probe_pads[name] = pad_shape(pad)
        if probe_pads.keys() != names:
            raise ValueError("Missing bottom test pad for relocated probe legend")
    logo = json.loads((compact_source / "bottom-logo.json").read_text())
    measurements = {}
    for mark in [*labels, {**logo, "name": "square ts"}]:
        expected = unary_union([
            LineString(route).buffer(mark["stroke_width_mm"] / 2, quad_segs=64)
            for route in mark["routes"]
        ])
        coverage = expected.intersection(ink).area / expected.area
        on_mask = expected.intersection(mask).area
        outside = expected.difference(outline).area
        measurements[mark["name"]] = {
            "plotted_fraction": round(coverage, 6),
            "mask_opening_overlap_mm2": round(on_mask, 6),
            "edge_overhang_mm2": round(outside, 6),
            "pass": coverage >= 0.9999 and on_mask < 0.000001 and outside < 0.000001,
        }
        if mark["name"] in probe_pads:
            own = expected.distance(probe_pads[mark["name"]])
            other = min(expected.distance(pad) for name, pad in probe_pads.items() if name != mark["name"])
            item = measurements[mark["name"]]
            item.update(own_pad_gap_mm=round(own, 6), next_probe_gap_mm=round(other, 6))
            item["pass"] = item["pass"] and 0.18 <= own <= 1.18 and other - own >= 0.179
    return measurements


def silkscreen_coverage(layer, letter, mask, outline, footprints):
    filename = letter + "_SilkScreen.gbr"
    _, flashes, warn[filename] = plot(filename)
    ink = compose(flashes)
    exposed = ink.intersection(outline).intersection(mask).intersection(surface_copper[layer])
    # List each affected footprint land once on each physical side, including unassigned lands.
    hits = []
    for land in rows("pcb_smtpad") + rows("pcb_plated_hole"):
        if layer not in land.get("layers", [land.get("layer")]):
            continue
        overlap = exposed.intersection(pad_shape(land)).area
        if overlap > 0.00001:
            hits.append({
                "component": footprints.get(land.get("pcb_component_id")),
                "land": land[land["type"] + "_id"],
                "ink_over_exposed_copper_mm2": round(overlap, 6),
            })
    outside = ink.difference(outline).area
    protected = protected_bottom_marks(ink, mask, outline, footprints) if layer == "bottom" else {}
    return {
        "protected_marks": protected,
        "ink_over_exposed_copper_mm2": round(exposed.area, 6),
        "ink_outside_outline_mm2": round(outside, 6),
        "affected_lands": sorted(hits, key=lambda hit: -hit["ink_over_exposed_copper_mm2"]),
        "pass": exposed.area <= 0.000001 and outside <= 0.000001,
    }


def plane_areas(outline):
    pcs = {
        r["pcb_component_id"]: sources[r["source_component_id"]]
        for r in rows("pcb_component")
    }
    dnp = {
        sources[r["source_component_id"]]
        for r in rows("pcb_component")
        if r.get("do_not_place")
    }
    res = {}
    printed_legends = {}
    for layer, letter in [("top", "F"), ("bottom", "B")]:
        files = {n: plot(letter + "_" + n + ".gbr") for n in ("Mask", "Paste")}
        mask, paste = [compose(files[k][1]) for k in ("Mask", "Paste")]
        printed_legends[layer] = silkscreen_coverage(layer, letter, mask, outline, pcs)
        exceptions = {}
        for k, (file, ps, warnings_) in files.items():
            if warnings_:
                exceptions[k] = warnings_
        projected = unary_union(
            [pad_shape(r) for r in rows("pcb_solder_paste") if r["layer"] == layer]
        )
        expected = [
            p
            for p in rows("pcb_smtpad") + rows("pcb_plated_hole")
            if layer in p.get("layers", [p.get("layer")])
            and not p.get("is_covered_with_solder_mask")
        ]
        absent = [
            p[p["type"] + "_id"]
            for p in expected
            if pad_shape(p).intersection(mask).area < 0.99 * pad_shape(p).area
        ]
        violations = [
            v["pcb_via_id"]
            for v in rows("pcb_via")
            if v.get("tented_on_" + layer)
            and pad_shape(v, True).intersection(mask).area > 1e-5
        ]
        no_pop = collections.Counter()
        probe_paste = []
        fitted_missing = collections.Counter()
        for p in expected:
            name = pcs.get(p.get("pcb_component_id"), "")
            paste_area = pad_shape(p).intersection(paste).area
            if p["type"] == "pcb_smtpad" and name not in dnp and paste_area < 1e-5:
                fitted_missing[name] += 1
            if paste_area > 1e-5:
                if name.startswith("TP_"):
                    probe_paste.append(name)
                if name in dnp:
                    no_pop[name] += 1
        res[layer] = {
            "stencil_and_mask_screen": mask_and_stencil(mask, paste, [
                (pcs[p["pcb_component_id"]] + "." + pp[p["pcb_port_id"]]["name"], pad_shape(p))
                for p in expected
            ], bare_side=projected.is_empty and not any(
                r["layer"] == layer and not r.get("do_not_place") for r in rows("pcb_component")
            )),
            "open_lands_checked": len(expected),
            "insufficient_mask_coverage": absent,
            "via_drills_exposed_by_mask": violations,
            "declared_paste_apertures": len(
                [r for r in rows("pcb_solder_paste") if r["layer"] == layer]
            ),
            "native_minus_plotted_paste_mm2": round(
                projected.difference(paste).area, 6
            ),
            "plotted_minus_native_paste_mm2": round(
                paste.difference(projected).area, 6
            ),
            "probes_with_paste": probe_paste,
            "dnp_lands_with_paste": dict(no_pop),
            "fitted_lands_without_paste": dict(fitted_missing),
            "warnings": exceptions,
        }
    return res, printed_legends


# LR180 is only invariant for apertures with half-turn symmetry. Treat any
# other rotated aperture as a reader limitation before accepting paste geometry.
rotation_issues = []
for letter in ["F", "B"]:
    text = (plot_dir / (letter + "_Paste.gbr")).read_text()
    definitions = dict(re.findall(r"%ADD(\d+)([^*]+)\*%", text))
    angle = 0
    selected = None
    for line in text.splitlines():
        if line.startswith("%LR"):
            angle = float(line[3:-2])
        if re.fullmatch(r"D\d+\*", line):
            selected = line[1:-1]
        if angle and line.endswith("D03*"):
            if angle != 180 or not definitions.get(selected, "").startswith(
                ("VERTPILL,", "HORZPILL,")
            ):
                rotation_issues.append([letter, angle, selected])

outline, _, warn["Edge_Cuts.gbr"] = plot("Edge_Cuts.gbr")
outline_geometry = unary_union(
    [LineString([(o.x1, o.y1), (o.x2, o.y2)]) for o in outline.objects]
)

profiles = list(polygonize(outline_geometry))
(expected_board,) = rows("pcb_board")
h, w = expected_board["height"] / 2, expected_board["width"] / 2
outline_pass = (
    len(profiles) == 1 and profiles[0].hausdorff_distance(box(-w, -h, w, h)) < 0.001
)
surfaces, printed_legends = plane_areas(unary_union(profiles))
pcb_ports = {e["pcb_port_id"]: e for e in rows("pcb_port")}
missing_endpoints = native_checks["missing_terminals"](
    board, sp, pcb_ports, net_names, sources, seen_ports
)
# Entire plotted islands acquire a net identity only from actual connected terminal lands.
# Unassigned copper must match an explicitly isolated footprint land on this project.
# Work on the plated-drill graph as well as each layer to catch a cross-layer bridge.
clearance_errors = []
unassigned_regions = {}
isolated_pad_gaps = []
isolated_refs = set()
clearance = expected_board["min_trace_to_pad_edge_clearance"]
for layer in layers:
    tree = indexes[layer]
    unassigned_regions[layer] = sum(
        not assigned[root(offset[layer] + i)] for i in range(len(tree.geometries))
    )
    for i, geom in enumerate(tree.geometries):
        owner = assigned[root(offset[layer] + i)]
        region_index = offset[layer] + i
        lands = isolated_lands.get(region_index, [])
        if lands and owner:
            isolated_pad_errors.append({
                "layer": layer, "pins": sorted(ref for ref, _ in lands),
                "connected_to": sorted(owner), "reason": "no-connect land touches assigned copper",
            })
        if not owner:
            names = sorted(ref for ref, _ in lands)
            if len(lands) != 1 or len(isolated_pin_ids[root(region_index)]) != 1:
                isolated_pad_errors.append({
                    "layer": layer, "pins": names, "bounds_mm": list(geom.bounds),
                    "reason": "copper island does not belong to one isolated footprint land",
                })
                continue
            ref, land = lands[0]
            isolated_refs.add(ref)
            # Allow one micrometre for plot registration and aperture polygonization.
            if not land.buffer(0.001).covers(geom) or not geom.buffer(0.001).covers(land):
                isolated_pad_errors.append({
                    "layer": layer, "pin": ref, "reason": "copper differs from isolated footprint land",
                })
            _, distances = tree.query_nearest(geom, exclusive=True, return_distance=True)
            if len(distances):
                gap = float(min(distances))
                isolated_pad_gaps.append((gap, layer, ref))
                if gap < clearance - 1e-5:
                    isolated_pad_errors.append({
                        "layer": layer, "pin": ref, "gap_mm": round(gap, 6),
                        "reason": "isolated pad clearance",
                    })
            continue
        for j in tree.query(geom, predicate="dwithin", distance=clearance):
            if i >= j:
                continue
            other = assigned[root(offset[layer] + int(j))]
            if not other or not owner.isdisjoint(other):
                continue
            gap = geom.distance(tree.geometries[j])
            if gap < clearance - 1e-5:
                clearance_errors.append(
                    {
                        "layer": layer,
                        "nets": [sorted(owner), sorted(other)],
                        "gap_mm": round(gap, 6),
                    }
                )
unreviewed_warnings = []
for filename, messages in warn.items():
    for msg in messages:
        if not (
            filename in drill_file.values()
            and msg == "G90 header statement found after end of header"
        ):
            unreviewed_warnings.append([filename, msg])
for layer, surface in surfaces.items():
    for file, messages in surface["warnings"].items():
        for msg in messages:
            if file != "Paste" or msg not in [
                'Unknown statement found: "LR0", ignoring.',
                'Unknown statement found: "LR180", ignoring.',
            ]:
                unreviewed_warnings.append([layer + "_" + file, msg])
known = set(net_names.values())
unseen = sorted(known - set(groups))
report = {
    "input_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "exporter_version": json.loads(
        Path("node_modules/circuit-json-to-gerber/package.json").read_text()
    )["version"],
    "reader_version": importlib.metadata.version("gerbonara"),
    "scope": "Terminal connectivity reconstructed from the polarity-composited four copper plots and distinct plated drill geometries. Aperture sampling does not qualify track impedance, current capacity, stencil thickness, assembly or a fabrication process.",
    "outline_centerline_bounds_mm": list(outline_geometry.bounds),
    "outline_pass": outline_pass,
    "distinct_drills": {k: len(v) for k, v in drills.items()},
    "drill_object_types": drill_counts,
    "drill_shape_or_position_mismatches": drill_errors,
    "through_via_plots": {
        "design_pad_min_mm": 0.45,
        "circular_plated_drill_mm": 0.30,
        "via_count": len(rows("pcb_via")),
        "matched_drills": len(via_rings),
        "complete_nominal_rings_by_layer": ring_matches,
        "errors": via_plot_errors,
    },
    "usb_ground_reference": measure_usb_reference(
        rows("pcb_trace"), net_names,
        {layer: [geometry for i, geometry in enumerate(indexes[layer].geometries)
                 if assigned[root(offset[layer] + i)] == {"GND"}]
         for layer in ("inner1", "inner2")},
    ),
    "terminal_net_count": len(groups),
    "unseen_source_nets": unseen,
    "terminal_shorted_net_groups": shorts,
    "open_nets_by_terminal_island_count": opens,
    "missing_pins": absent,
    "assigned_plotted_ports": len(seen_ports),
    "missing_endpoints": missing_endpoints,
    "usb_esd_pad_connections": [
        surface_pad_neck("USB_" + signal, "U_ESD." + signal + "1", "U_ESD." + signal + "2")
        for signal in ("DP", "DM")
    ],
    "charge_pump_pad_connection": surface_pad_neck("VCP", "U_DRV.VCP", "C_VCP.pin1"),
    "named_region_clearance_mm": clearance,
    "named_region_clearance_errors": clearance_errors,
    "regions_without_assigned_terminals": unassigned_regions,
    "isolated_footprint_lands": sorted(isolated_refs),
    "isolated_pad_errors": isolated_pad_errors,
    "minimum_isolated_pad_gap": (
        dict(zip(("gap_mm", "layer", "pin"), min(isolated_pad_gaps))) if isolated_pad_gaps else None
    ),
    "unreviewed_reader_warnings": unreviewed_warnings,
    "split_pins": split,
    "lands_below_99_percent_plot_coverage": land_loss,
    "surfaces": surfaces,
    "silkscreen_coverage": printed_legends,
    "unsupported_paste_rotations": rotation_issues,
    "reader_warnings": warn,
}
# Compare plotted pad entry against the board's minimum signal copper width.
esd_minimum_width = expected_board["min_trace_width"]
report["usb_esd_minimum_connection_width_mm"] = esd_minimum_width
esd_failures = [
    pair for pair in report["usb_esd_pad_connections"]
    if pair["same_layer_width_mm"] is None or pair["same_layer_width_mm"] + 0.000001 < esd_minimum_width
]
report["usb_esd_narrow_connections"] = esd_failures
lost_groups = []
if args.preserve_joins:
    reference = json.loads(args.preserve_joins.read_text())["groups_by_net"]
    measured = {net: islands.values() for net, islands in terminals_by_island.items()}
    lost_groups = disconnected_reference_groups(reference, measured)
    report["disconnected_reference_groups"] = lost_groups
report["cam_checks_pass"] = not lost_groups and not any(
    (
        drill_errors,
        via_plot_errors,
        esd_failures,
        not outline_pass,
        any(not legend["pass"] for legend in printed_legends.values()),
        unseen,
        absent,
        shorts,
        opens,
        split,
        land_loss,
        missing_endpoints,
        unreviewed_warnings,
        clearance_errors,
        isolated_pad_errors,
        rotation_issues,
    )
) and all(
    not any(
        (
            v["insufficient_mask_coverage"],
            v["via_drills_exposed_by_mask"],
            v["probes_with_paste"],
            v["dnp_lands_with_paste"],
            v["fitted_lands_without_paste"],
            v["native_minus_plotted_paste_mm2"] > 0.001,
            v["plotted_minus_native_paste_mm2"] > 0.001,
        )
    )
    for v in surfaces.values()
)
protected_marks_pass = all(mark["pass"] for mark in printed_legends["bottom"]["protected_marks"].values())
report["cam_checks_pass"] = report["cam_checks_pass"] and protected_marks_pass
if args.measure_single_sided_power:
    report["driver_ground_connections"] = [
        surface_pad_neck("GND", "U_DRV.EP", pin)
        for pin in ("U_DRV.GND", "U_DRV.GND18", "U_DRV.ROSC", "C_DRV_LOGIC.pin2")
    ]
    report["buck_input_connection"] = surface_pad_neck("LOGIC_IN", "U_BUCK.VIN", "C_BUCK_IN.pin1")
    report["core_supply_connections"] = [
        surface_pad_neck("V1V1", "U_MCU.DVDD50", pin)
        for pin in ("U_MCU.VREG_OUT", "C_DV50.pin1")
    ]
    report["buck_surface_connections"] = [
        surface_pad_neck("BUCK_BST", "U_BUCK.BST", "C_BOOTSTRAP.pin1"),
        surface_pad_neck("BUCK_SW", "U_BUCK.SW", "C_BOOTSTRAP.pin2"),
        surface_pad_neck("BUCK_SW", "U_BUCK.SW", "L_BUCK.pin1"),
    ]
report["manufacturing_qualified"] = False
(plot_dir / "cam-readback.json").write_text(json.dumps(report, indent=2) + "\n")
print(
    "Terminal nets",
    len(groups),
    "open",
    len(opens),
    "shorted groups",
    len(shorts),
    "fitted lands missing paste",
    sum(sum(v["fitted_lands_without_paste"].values()) for v in surfaces.values()),
)
silkscreen_ok = all(face["pass"] for face in printed_legends.values())
raise SystemExit(0 if (silkscreen_ok or not args.require_clean_silkscreen) and not via_plot_errors and not lost_groups and not esd_failures and protected_marks_pass and (args.report_only or report["cam_checks_pass"]) else 1)
