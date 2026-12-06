"""Export a development BOM and verified board-frame placements for NEMA14 JST."""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def write_csv(path, header, rows):
    with path.open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def load_fitted(board):
    source = {x["source_component_id"]: x for x in board if x["type"] == "source_component"}
    footprints = [x for x in board if x["type"] == "pcb_component"]
    require(len(source) == len(footprints), "Source component and footprint counts differ")
    require({x["source_component_id"] for x in footprints} == set(source), "Missing or repeated footprint owner")
    fitted, dnp = {}, []
    for footprint in footprints:
        part = source[footprint["source_component_id"]]
        name = part["name"]
        require(name and name not in fitted and name not in dnp, f"Duplicate or blank reference {name!r}")
        if footprint["do_not_place"]:
            dnp.append(name)
            continue
        codes = part.get("supplier_part_numbers", {}).get("jlcpcb", [])
        require(len(codes) == 1 and codes[0] and part.get("manufacturer_part_number"),
                f"Missing or ambiguous fitted part identity for {name}")
        require(footprint["layer"] in ("top", "bottom"), f"Invalid placement side for {name}")
        fitted[name] = (part["manufacturer_part_number"], codes[0], footprint)
    return fitted, sorted(dnp)


def compare_positions(fitted, positions, kicad_origin):
    seen = set()
    ignored_paste = 0
    max_error = 0.0
    with positions.open(newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            name = row["Ref"]
            if not name and not row["Val"] and row["Package"].startswith("solderpaste_"):
                ignored_paste += 1
                continue
            require(name in fitted and name not in seen, f"Unexpected or repeated placement {name!r}")
            footprint = fitted[name][2]
            center = footprint["center"]
            xy = (float(row["PosX"]) - kicad_origin[0], float(row["PosY"]) - kicad_origin[1])
            error = math.dist(xy, (center["x"], center["y"]))
            angle_error = math.remainder(float(row["Rot"]) - footprint["rotation"], 360)
            require(error <= 0.000002 and abs(angle_error) <= 0.000002 and row["Side"] == footprint["layer"],
                    f"Position, orientation or side mismatch for {name}")
            max_error = max(error, max_error)
            seen.add(name)
    require(seen == set(fitted), f"Missing fitted placements {sorted(set(fitted) - seen)}")
    return ignored_paste, max_error


def verify_copper_transfer(board, kicad_board, origin):
    import pcbnew as pcb

    design = pcb.LoadBoard(str(kicad_board))
    owners = {e["source_component_id"]: e["name"] for e in board if e["type"] == "source_component"}
    ports = {e["source_port_id"]: e for e in board if e["type"] == "source_port"}
    assignments = {e["pcb_port_id"]: ports[e["source_port_id"]] for e in board
                   if e["type"] == "pcb_port" and e.get("source_port_id") in ports}
    nets = {e["subcircuit_connectivity_map_key"]: e["name"] for e in board if e["type"] == "source_net"}
    by_owner = {}
    for name in owners.values():
        fp = design.FindFootprintByReference(name)
        require(fp is not None, f"Missing KiCad footprint {name}")
        by_owner[name] = [pad for pad in fp.Pads()
                          if pad.GetAttribute() != pcb.PAD_ATTRIB_NPTH and
                          (pad.IsOnLayer(pcb.F_Cu) or pad.IsOnLayer(pcb.B_Cu))]
    used = set()
    counts = Counter()
    worst = 0.0
    for land in board:
        if land["type"] not in ("pcb_smtpad", "pcb_plated_hole"):
            continue
        port = assignments.get(land.get("pcb_port_id"))
        require(port is not None, f"Unmapped native land {land[land['type'] + '_id']}")
        ref = owners[port["source_component_id"]]
        number = str(port["pin_number"])
        name = nets.get(port.get("subcircuit_connectivity_map_key"), "")
        polygons = land.get("points")
        if polygons:
            # Custom KiCad pads have a local anchor. Compare bounding-box centers in board coordinates.
            xy = tuple((min(p[k] for p in polygons) + max(p[k] for p in polygons)) / 2 for k in ("x", "y"))
        else:
            xy = (land["x"], land["y"])

        def position_error(pad):
            pos = pad.GetPosition()
            x, y = pos.x, pos.y
            if polygons:
                bb = pad.GetBoundingBox()
                x = (bb.GetLeft() + bb.GetRight()) / 2
                y = (bb.GetTop() + bb.GetBottom()) / 2
            return math.dist(xy, (x / 1e6 - origin[0], -y / 1e6 - origin[1]))

        matches = [pad for pad in by_owner[ref] if pad.GetNumber() == number and pad.GetNetname() == name]
        require(matches, f"Missing KiCad copper for {ref}.{number} on {name!r}")
        matched = min(matches, key=position_error)
        key = (ref, matched.m_Uuid.AsString())
        error = position_error(matched)
        require(key not in used and error <= 0.000003, f"Duplicate or misplaced land {ref}.{number}")
        if land["type"] == "pcb_smtpad":
            side = pcb.F_Cu if land["layer"] == "top" else pcb.B_Cu
            other = pcb.B_Cu if side == pcb.F_Cu else pcb.F_Cu
            require(matched.IsOnLayer(side) and not matched.IsOnLayer(other), f"Incorrect copper side {ref}.{number}")
        else:
            require(matched.GetAttribute() == pcb.PAD_ATTRIB_PTH and matched.IsOnLayer(pcb.F_Cu) and
                    matched.IsOnLayer(pcb.B_Cu), f"Incorrect plated land {ref}.{number}")
        worst = max(worst, error)
        used.add(key)
        counts["assigned" if name else "unassigned"] += 1
    expected = sum(len(v) for v in by_owner.values())
    require(len(used) == expected, f"Checked {len(used)} of {expected} KiCad footprint copper lands")
    return {"matched_copper_lands": len(used), "assigned": counts["assigned"], "unassigned": counts["unassigned"],
            "maximum_center_error_mm": round(worst, 10)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path, help="Fresh compact circuit JSON")
    parser.add_argument("kicad_board", type=Path, help="KiCad board exported from the same circuit JSON")
    parser.add_argument("positions", type=Path, help="KiCad POS CSV exported with --exclude-dnp and both sides")
    parser.add_argument("output_directory", type=Path)
    parser.add_argument("--kicad-origin", nargs=2, type=float, required=True, metavar=("X", "Y"),
                        help="Board center in KiCad POS coordinates, in mm")
    args = parser.parse_args()
    data = args.board.read_bytes()
    board = json.loads(data)
    outlines = [row for row in board if row["type"] == "pcb_board"]
    require(len(outlines) == 1 and all(abs(outlines[0][key] - 31.4) < 0.000001
                                      for key in ("width", "height")), "Expected the 31.4 mm compact board")
    fitted, dnp = load_fitted(board)
    dropped, error = compare_positions(fitted, args.positions, args.kicad_origin)
    transfer = verify_copper_transfer(board, args.kicad_board, args.kicad_origin)
    groups = defaultdict(list)
    placement_rows = []
    for ref, (mpn, code, footprint) in sorted(fitted.items()):
        groups[mpn, code].append(ref)
        center = footprint["center"]
        placement_rows.append([ref, f"{center['x']:.6f}", f"{center['y']:.6f}", footprint["layer"],
                               f"{footprint['rotation'] % 360:.6f}"])
    bom_rows = [[mpn, code, len(refs), ",".join(refs)] for (mpn, code), refs in sorted(groups.items())]
    output = args.output_directory
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "fitted-bom.csv", ["Manufacturer part number", "LCSC part", "Quantity", "Designators"], bom_rows)
    write_csv(output / "placements.csv", ["Designator", "Board X (mm)", "Board Y (mm)", "Side", "CAD rotation (deg)"],
              placement_rows)
    report = {
        "board_sha256": hashlib.sha256(data).hexdigest(),
        "fitted": len(fitted), "fitted_part_numbers": len(groups),
        "sides": dict(sorted(Counter(row[3] for row in placement_rows).items())), "do_not_place": dnp,
        "ignored_unreferenced_paste_shapes": dropped, "kicad_pos_board_center_mm": args.kicad_origin,
        "maximum_native_to_kicad_position_error_mm": round(error, 10),
        "copper_transfer": transfer, "fabrication_release": False,
    }
    (output / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
