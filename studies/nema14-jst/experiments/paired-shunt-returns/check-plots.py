"""Check the motor-driver returns and split stencil on freshly plotted NEMA14 JST artwork."""
import argparse
import hashlib
import json
import math
import runpy
import subprocess
from pathlib import Path

from gerbonara import ExcellonFile, GerberFile
from gerbonara.graphic_objects import Flash
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

here = Path(__file__).resolve().parent
study = here.parents[1]
artwork = runpy.run_path(str(here.parent / "compact-locality-routing/check-usb-bypass.py"))["artwork"]


def export(board, directory):
    directory.mkdir(parents=True, exist_ok=False)
    script = """
      import {convertCircuitJsonToGerberFiles} from "circuit-json-to-gerber"
      const [board, dir] = process.argv.slice(-2)
      const plots = convertCircuitJsonToGerberFiles(await Bun.file(board).json(), {flip_y_axis: false})
      for (const [name, content] of Object.entries(plots)) await Bun.write(dir + "/" + name, content)
    """
    subprocess.run(["bun", "-e", script, str(board.resolve()), str(directory.resolve())], cwd=study, check=True)


def verify(board, directory, checkpoint=None, reservation_output=None):
    native = json.loads(board.read_text())
    index = {e[e["type"] + "_id"]: e for e in native if e["type"] + "_id" in e}
    if reservation_output is not None and checkpoint is None:
        raise ValueError("Writing routed reservations requires the exact board checkpoint")
    if checkpoint is None:
        expected = json.loads((here / "paths.json").read_text())
    else:
        contract = json.loads(checkpoint.read_bytes())
        if hashlib.sha256(board.read_bytes()).hexdigest() != contract["board_sha256"]:
            raise ValueError("The shunt paths require the exact reviewed board")
        pairs = contract["shunt_return_traces"]
        if set(pairs) != {"R_SA.pin2", "R_SB.pin2"}:
            raise ValueError("Both motor shunt returns must be checked")
        ground, = [row["source_net_id"] for row in native if row["type"] == "source_net" and row["name"] == "GND"]
        expected = []
        for pin, (top, inner) in pairs.items():
            path = {"pin": pin}
            for key, layer, number in (("top", "top", top), ("inner", "inner1", inner)):
                trace = index[f"compact_routed_trace_{number}"]
                route = trace["route"]
                if trace["source_net_id"] != ground or len(route) < 2 or any(
                    p["route_type"] != "wire" or p["layer"] != layer or p["width"] != 0.60 for p in route
                ):
                    raise ValueError(f"{pin} requires a 0.60 mm ground trace on {layer}")
                path[key] = [(p["x"], p["y"]) for p in route]
            expected.append(path)

    def pin_name(pad):
        port = index[pad["pcb_port_id"]]
        pin = index[port["source_port_id"]]
        return index[pin["source_component_id"]]["name"] + "." + pin["name"]
    pads = {pin_name(e): e for e in native if e["type"] == "pcb_smtpad" and e.get("pcb_port_id")}
    ep = pads["U_DRV.EP"]
    ep_land = box(ep["x"] - ep["width"]/2, ep["y"] - ep["height"]/2,
                  ep["x"] + ep["width"]/2, ep["y"] + ep["height"]/2)
    paste = artwork(directory / "F_Paste.gbr")
    windows = sorted(paste.intersection(ep_land).geoms, key=lambda g: g.centroid.x)
    assert len(windows) == 2
    ink = unary_union(windows)
    assert abs(ink.area - (2.23999552 ** 2)) < 0.0002
    assert ink.centroid.distance(ep_land.centroid) < 0.0001
    web = windows[0].distance(windows[1])
    assert abs(web - 0.52) < 0.0001
    holes = artwork(directory / "drill-L1-L4.drl", drill=True)
    nonplated = artwork(directory / "drill_npth.drl", drill=True)
    plated = ExcellonFile.open(directory / "drill-L1-L4.drl")
    copper = {name: artwork(directory / file) for name, file in (("top","F_Cu.gbr"), ("inner","In1_Cu.gbr"))}
    marks = []
    results = []
    reservations = []
    for path in expected:
        source = pads[path["pin"]]
        assert math.dist(path["top"][0], (source["x"], source["y"])) < 0.00001
        assert math.dist(path["top"][-1], path["inner"][0]) < 0.00001
        points = [path["inner"][0], path["inner"][-1]]
        assert ep_land.buffer(-0.30).covers(Point(points[1]))
        disks = []
        hits = []
        for position, land in zip(points, (0.45, 0.60)):
            vias = [e for e in native if e["type"] == "pcb_via" and math.dist((e["x"], e["y"]), position) < 0.00001]
            assert len(vias) == 1 and vias[0]["hole_diameter"] == 0.30 and vias[0]["outer_diameter"] == land
            if reservation_output is not None:
                assert vias[0]["source_net_id"] == ground and set(vias[0]["layers"]) == {"top", "inner1", "inner2", "bottom"}
            drills = [p for p in plated.objects if isinstance(p, Flash) and abs(p.tool.diameter - 0.30) < 0.00001 and math.dist((p.x,p.y), position) < 0.000075]
            assert len(drills) == 1
            hit = drills[0]
            disk = Point(hit.x, hit.y).buffer(0.15, quad_segs=96)
            disks.append(disk.buffer(0.0002))
            hits.append({"x": hit.x, "y": hit.y, "drill_to_paste_mm": disk.distance(paste)})
        assert hits[1]["drill_to_paste_mm"] >= 0.10
        marks.append((hits[1]["x"], hits[1]["y"]))
        unrelated = holes.difference(unary_union(disks)).union(nonplated)
        lengths = []
        for layer in ("top", "inner"):
            line = LineString(path[layer])
            swept = line.buffer(0.30 - 0.0002, quad_segs=96)
            assert copper[layer].buffer(0.00004).covers(swept) and not unrelated.intersects(swept)
            lengths.append(line.length)
        length = sum(lengths)
        assert length <= 5
        if reservation_output is not None:
            reservations.append({
                "source": path["pin"],
                "source_pcb_port_id": source["pcb_port_id"],
                "target": "U_DRV.EP",
                "source_layer": "top",
                "top_stub": path["top"],
                "inner1_path": path["inner"],
                "via_centers": points,
                "path_length_mm": length,
                "locality_pass": length <= 5,
            })
        results.append({"pin": path["pin"], "plotted_xy_mm": length, "barrels": hits})
    marker = directory / "review-only-sk.gbr"
    flashes = "".join(f"X{round(x*1e6)}Y{round(y*1e6)}D03*\n" for x,y in marks)
    marker.write_text("G04 Review only - motor driver vias for selective epoxy fill and planar cap*\n"
                      "%FSLAX46Y46*%\n%MOMM*%\n%TF.SameCoordinates,Original*%\n"
                      "%TF.FileFunction,Other,SelectiveViaFill*%\n%LPD*%\n%ADD10C,0.300000*%\nD10*\n" + flashes + "M02*\n")
    plotted = GerberFile.open(marker).objects
    assert len(plotted) == len(set(marks)) == 2
    for flash, position in zip(plotted, marks):
        assert isinstance(flash, Flash) and math.dist((flash.x, flash.y), position) < 0.000002
        disk = Point(flash.x, flash.y).buffer(0.15)
        assert sum(h.intersects(disk) for h in holes.geoms) == 1 and not nonplated.intersects(disk)
    if reservation_output is not None:
        report = {"board_sha256": contract["board_sha256"], "return_corridors": reservations}
        reservation_output.write_text(json.dumps(report, indent=2) + "\n")
    return {"returns": results, "stencil_web_mm": web, "plotted_paste_area_mm2": ink.area,
            "plotted_paste_coverage": ink.area / ep_land.area, "centroid_error_mm": ink.centroid.distance(ep_land.centroid),
            "minimum_land_edge_margin_mm": ink.distance(ep_land.boundary), "manufacturing_qualified": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--plot", action="store_true")
    parser.add_argument("--checkpoint", type=Path, help="Read the measured shunt traces from the exact checkpoint board")
    parser.add_argument("--write-reservations", type=Path, help="Save the CAM-verified return paths for the routed critical-path check")
    args = parser.parse_args()
    if args.plot:
        export(args.board, args.directory)
    result = verify(args.board, args.directory, args.checkpoint, args.write_reservations)
    print(json.dumps(result, indent=2))
