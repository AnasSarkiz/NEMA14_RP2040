"""Read the NEMA14 JST USB-C shell slots from the plated drill file in millimetres."""
import argparse
import json
import math
from pathlib import Path

from gerbonara import ExcellonFile
from gerbonara.graphic_objects import Line


def check(board, drill):
    native = json.loads(board.read_bytes())
    index = {e[e["type"] + "_id"]: e for e in native if e["type"] + "_id" in e}
    slots = [p for p in ExcellonFile.open(drill).objects if isinstance(p, Line)]
    expected = {"SHELL1": 1.40, "SHELL2": 1.70, "SHELL3": 1.70, "SHELL4": 1.40}
    found = set()
    for hole in native:
        if hole["type"] != "pcb_plated_hole":
            continue
        component = index[hole["pcb_component_id"]]
        ref = index[component["source_component_id"]]["name"]
        if ref not in {"J_PD", "J_DATA"}:
            continue
        port = index[index[hole["pcb_port_id"]]["source_port_id"]]
        pin, = [name for name in [port["name"], *port.get("port_hints", [])] if name in expected]
        if (ref, pin) in found:
            raise ValueError(f"Duplicate {ref}.{pin}")
        center = (hole["x"], hole["y"])
        matches = [p for p in slots if math.dist(center, ((p.x1 + p.x2)/2, (p.y1 + p.y2)/2)) < 0.001]
        if len(matches) != 1:
            raise ValueError(f"Expected one plated slot at {ref}.{pin}")
        slot = matches[0]
        slots.remove(slot)
        width = slot.tool.diameter
        length = width + math.hypot(slot.x2 - slot.x1, slot.y2 - slot.y1)
        if abs(width - 0.60) > 0.001 or abs(length - expected[pin]) > 0.001:
            raise ValueError(f"{ref}.{pin} measures {width:.4f} × {length:.4f} mm")
        found.add((ref, pin))
    if found != {(ref, pin) for ref in ("J_PD", "J_DATA") for pin in expected}:
        raise ValueError("Both receptacles require four distinct shell slots")
    print("All eight plated USB-C shell slots match the HRO drawing within 0.001 mm.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("plated_drill", type=Path)
    args = parser.parse_args()
    check(args.board, args.plated_drill)
