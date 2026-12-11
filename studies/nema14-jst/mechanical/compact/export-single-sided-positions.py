"""Write a checked NEMA14 JST placement CSV using KiCad's millimetre XY convention."""
import argparse
import csv
import io
import json
import math
import re
from pathlib import Path
import subprocess
import tempfile


def check_rows(board, rows):
    source_names = {r["source_component_id"]: r["name"] for r in board if r["type"] == "source_component"}
    part_numbers = {r["name"]: r["manufacturer_part_number"] for r in board
                    if r["type"] == "source_component" and r.get("manufacturer_part_number")}
    components = {r["pcb_component_id"]: r for r in board if r["type"] == "pcb_component"}
    fitted = {source_names[r["source_component_id"]]: r for r in components.values() if r["do_not_place"] is False}
    if len(fitted) != 96 or any(r["layer"] != "top" for r in fitted.values()):
        raise ValueError("Expected 96 fitted top-side parts")

    # The pinned export places native (0, 0) at KiCad (100, 100).
    # Position CSV uses Y up. Preserve that CSV coordinate frame unchanged.
    def native_xy(row):
        return float(row["PosX"]) - 100, float(row["PosY"]) + 100

    def xy(record):
        return record["x"], record["y"]

    anchors = {}
    for r in board:
        if r["type"] == "pcb_plated_hole":
            owner = source_names[components[r["pcb_component_id"]]["source_component_id"]]
            if owner in {"J_DATA", "J_PD"}:
                anchors[xy(r)] = owner
    paste_sites = {}
    for r in board:
        if r["type"] != "pcb_solder_paste" or r.get("pcb_component_id") or r.get("pcb_smtpad_id"):
            continue
        if r["layer"] != "top" or r["shape"] != "rotated_pill" or xy(r) not in anchors:
            raise ValueError(f"Unexpected standalone aperture {r['pcb_solder_paste_id']}")
        paste_sites[xy(r)] = anchors[xy(r)]
    if sorted(paste_sites.values()) != ["J_DATA"] * 4 + ["J_PD"] * 4:
        raise ValueError("Expected four shield paste sites at each USB receptacle")

    placed, helpers = {}, set()
    for row in rows:
        ref = row["Ref"]
        if row["Side"] != "top":
            raise ValueError(f"Underside placement in KiCad output: {ref!r}")
        if not ref:
            sites = [p for p in paste_sites if math.dist(p, native_xy(row)) <= 0.000002]
            if (row["Val"] or not row["Package"].startswith("solderpaste_top_rotated_pill_")
                    or len(sites) != 1 or sites[0] in helpers):
                raise ValueError(f"Unrecognized anonymous placement: {row}")
            helpers.add(sites[0])
            continue
        if ref not in fitted or ref in placed or not row["Package"]:
            raise ValueError(f"Unexpected, duplicate or unidentified placement: {ref}")
        # KiCad substitutes underscores for spaces and parentheses in library IDs.
        package = re.sub(r"[ ()]+", "_", part_numbers[ref]).strip("_")
        if row["Package"] != package:
            raise ValueError(f"Wrong manufacturer part number for {ref}: {row['Package']}")
        part = fitted[ref]
        angle = (float(row["Rot"]) - part["rotation"] + 180) % 360 - 180
        if not math.dist(native_xy(row), xy(part["center"])) <= 0.000002 or not abs(angle) <= 0.000002:
            raise ValueError(f"KiCad and native placement disagree for {ref}")
        placed[ref] = row
    if fitted.keys() != placed.keys():
        raise ValueError(f"Missing fitted parts: {sorted(fitted.keys() - placed.keys())}")
    return [placed[n] for n in sorted(placed)], len(helpers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("circuit_json", type=Path)
    parser.add_argument("kicad_pcb", type=Path)
    parser.add_argument("output_csv", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw.csv"
        subprocess.run(["kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm",
                        "--side", "both", "--exclude-dnp", "-o", str(raw), str(args.kicad_pcb)], check=True)
        with raw.open(newline="") as f:
            reader = csv.DictReader(f)
            fitted, skipped = check_rows(json.loads(args.circuit_json.read_text()), reader)
            fields = reader.fieldnames
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(fitted)
    args.output_csv.write_text(output.getvalue())
    print(f"{len(fitted)} fitted top placements and zero bottom. Removed {skipped} verified USB shield paste helpers.")


if __name__ == "__main__":
    main()
