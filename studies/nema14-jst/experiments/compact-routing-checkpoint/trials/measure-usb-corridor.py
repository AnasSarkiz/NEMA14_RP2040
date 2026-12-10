"""Measure the proposed USB D− corridor against the fabricated layer artwork."""
import argparse
import json
import runpy
from pathlib import Path

from shapely.geometry import LineString, Point
from shapely.ops import unary_union


def measure(board, plots, witness):
    elements = json.loads(board.read_bytes())
    components = {row["source_component_id"]: row["name"] for row in elements if row["type"] == "source_component"}
    ports = {row["source_port_id"]: components[row["source_component_id"]] + "." + row["name"]
             for row in elements if row["type"] == "source_port"}
    centres = {ports[row["source_port_id"]]: Point(row["x"], row["y"]) for row in elements if row["type"] == "pcb_port"}
    artwork = runpy.run_path(str(Path(__file__).resolve().parents[2] /
                                  "compact-locality-routing/check-usb-bypass.py"))["artwork"]
    ground_sites = runpy.run_path(str(Path(__file__).with_name("compare-ground.py")))["ground_sites"](board)
    inner = artwork(plots / "In1_Cu.gbr")
    ground = unary_union([p for p in inner.geoms if any(p.covers(g) for g in ground_sites.values())])
    line = LineString(witness["points"])
    band = line.buffer(witness["width_mm"] / 2, quad_segs=64)
    top = artwork(plots / "F_Cu.gbr")
    def island(name):
        matches = [part for part in top.geoms if part.covers(centres[name])]
        if len(matches) != 1:
            raise ValueError(f"Expected one plotted top island for {name}")
        return matches[0]
    if not island("U_ESD.DM1").covers(Point(line.coords[0])) or not island("R_DM.pin2").covers(Point(line.coords[-1])):
        raise ValueError("Proposed centreline endpoints no longer touch the two intended D− islands")
    unsupported = band.difference(ground).area
    dp_overlap = band.intersection(island("R_DP.pin2")).area
    return {"width_mm": witness["width_mm"], "length_mm": line.length,
            "unsupported_area_mm2": unsupported, "existing_dp_overlap_mm2": dp_overlap}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("plots", type=Path)
    parser.add_argument("witness", type=Path)
    parser.add_argument("--require-coverage", action="store_true")
    args = parser.parse_args()
    result = measure(args.board, args.plots, json.loads(args.witness.read_bytes()))
    print(json.dumps(result, indent=2))

    if args.require_coverage and result["unsupported_area_mm2"] > 1e-6:
        raise SystemExit("The candidate corridor crosses a gap in plotted first-inner ground")
