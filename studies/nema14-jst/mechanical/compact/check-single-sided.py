"""Require single-sided assembly and the exact compact electrical inventory."""
import argparse
import csv
import json
import runpy
from pathlib import Path

root = Path(__file__).resolve().parent
wago = runpy.run_path(str(root / "check-wago.py"))
probes = {"TP_3V3", "TP_GND", "TP_SWDIO", "TP_SWCLK", "TP_RUN", "TP_BOOT", "TP_BOOT_GND"}
bottom = probes | {"U_ENCODER"}
top_dnp = {"C_ENCODER", "C_ENCODER_BULK"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(board, reference):
    inventory = wago["inventory"]
    require(inventory(board) == inventory(reference), "Compact component, population or pin-to-net mapping changed")
    wago["check_sheet_symbols"](board)
    sources = {r["source_component_id"]: r["name"] for r in board if r["type"] == "source_component"}
    parts = {sources[r["source_component_id"]]: r for r in board if r["type"] == "pcb_component"}
    require(len(parts) == len(sources) == 106, "Expected 106 distinct component owners")
    require({n for n,p in parts.items() if p["layer"] == "bottom"} == bottom, "Unexpected underside population")
    require({n for n,p in parts.items() if p["do_not_place"]} == bottom | top_dnp, "Unexpected DNP configuration")
    fitted = {n for n,p in parts.items() if p["layer"] == "top" and p["do_not_place"] is False}
    require(len(fitted) == 96, "All 96 fitted parts must be on top")
    lands = [r for r in board if r["type"] in ("pcb_smtpad", "pcb_plated_hole")]
    for n in probes:
        pads = [r for r in lands if r.get("pcb_component_id") == parts[n]["pcb_component_id"]]
        require(len(pads) == 1 and pads[0].get("layer") == "bottom" and not pads[0]["is_covered_with_solder_mask"],
                f"Expected one accessible bare copper probe pad for {n}")
    require(len(lands) == 374, "Changed physical land count")
    require(sum(r["type"] == "source_net" for r in board) == 70, "Changed net count")
    paste = [r for r in board if r["type"] == "pcb_solder_paste"]
    require(len(paste) > 0 and all(r["layer"] == "top" for r in paste), "All stencil apertures must be on top")
    nopaste = {p["pcb_component_id"] for n,p in parts.items() if n in top_dnp | bottom}
    blanklands = {r.get("pcb_smtpad_id") for r in lands if r.get("pcb_component_id") in nopaste}
    require(all(r.get("pcb_component_id") not in nopaste and r.get("pcb_smtpad_id") not in blanklands for r in paste), "DNP aperture")
    print(f"96 top-side fitted parts, 8 bottom DNP footprints, 2 top DNP capacitors, {len(paste)} top apertures, 0 bottom.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("--reference", type=Path, default=root / "board.circuit.json")
    parser.add_argument("--positions", type=Path, help="Verify the handed-off CSV against this native placement")
    args = parser.parse_args()
    board = json.loads(args.board.read_text())
    check(board, json.loads(args.reference.read_text()))
    if args.positions:
        verify = runpy.run_path(str(root / "export-single-sided-positions.py"))["check_rows"]
        with args.positions.open(newline="") as source:
            placements, helpers = verify(board, csv.DictReader(source))
        require(helpers == 0, "The handed-off CSV contains stencil aperture helpers")
        print(f"Verified {len(placements)} placement rows, part numbers, faces, centres and rotations.")
