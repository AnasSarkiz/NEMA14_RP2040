"""Check compact-board signal layers and phase lengths against the project policy."""
import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

from shapely.geometry import Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
PHASE = {"A_PLUS", "A_MINUS", "B_PLUS", "B_MINUS", "A_DRV_PLUS", "B_DRV_PLUS"}
USB = {"USB_DP", "USB_DM", "MCU_DP", "MCU_DM"}

def measure(board, policy):
    names = {r["source_net_id"]:r["name"] for r in board if r["type"]=="source_net"}
    sections = []
    errors = []
    phase_totals = defaultdict(float)
    for trace in (r for r in board if r["type"]=="pcb_trace"):
        net = names[trace["source_net_id"]]
        current = None
        for a, b in zip(trace["route"], trace["route"][1:]):
            if a["route_type"] != "wire" or b["route_type"] != "wire" or a["layer"] != b["layer"]:
                current = None
                continue
            layer = a["layer"]
            if net in USB and layer in ("inner1","inner2") and not policy["USB_inner_signal_tracks_allowed"]:
                errors.append(f"{net} has USB signal copper on {layer}")
            if layer != "inner1":
                current = None
                continue
            if current is None:
                current = {"trace":trace["pcb_trace_id"], "net":net, "length_mm":0.0, "min_width_mm":a["width"]}
                sections.append(current)
            length = math.hypot(a["x"]-b["x"], a["y"]-b["y"])
            current["length_mm"] += length
            current["min_width_mm"] = min(current["min_width_mm"], a["width"], b["width"])
            if net in PHASE:
                phase_totals[net] += length
    for s in sections:
        net = s["net"]
        limit = policy["maximum_inner1_trace_section_length_mm"]
        if net.startswith("QSPI_") or net in {"XIN","XOUT","XTAL_OUT"}:
            limit = min(limit, policy["maximum_clock_or_flash_inner1_section_mm"])
        if net=="A_MINUS":
            limit = min(limit, policy["maximum_A_MINUS_inner1_section_mm"])
        if net not in policy["inner1_allowed_nets"]:
            errors.append(f"{net} is outside the inner1 allowlist")
        if s["length_mm"] > limit + 1e-6:
            errors.append(f"{s['trace']} on {net} measures {s['length_mm']:.4f} mm against {limit:g} mm")
        if net in PHASE:
            minimum=policy["minimum_phase_inner1_width_mm"]
            if net=="A_MINUS":
                minimum=max(minimum,policy["minimum_A_MINUS_inner1_width_mm"])
            if s["min_width_mm"] < minimum-1e-6:
                errors.append(f"{s['trace']} on {net} has inner1 width below {minimum:g} mm")
    for net, length in phase_totals.items():
        limit = policy["maximum_total_phase_inner1_length_mm"]
        if length > limit + 1e-6:
            errors.append(f"{net} totals {length:.4f} mm on inner1 against {limit:g} mm")
    def ring(record):
        return [(p["x"],p["y"]) for p in record["vertices"]]
    pours=[]
    for p in board:
        if p["type"]=="pcb_copper_pour" and p["layer"]=="inner1" and names[p["source_net_id"]]=="GND":
            shape=p["brep_shape"]
            pours.append(Polygon(ring(shape["outer_ring"]),[ring(h) for h in shape["inner_rings"]]))
    fill=unary_union(pours)
    areas=[fill.area] if fill.geom_type=="Polygon" else [g.area for g in fill.geoms]
    main=max(areas,default=0)
    if main < policy["required_main_inner1_ground_region_area_mm2"]-1e-6:
        errors.append("Main ground polygon area is below the project limit")
    return {"inner1_sections":sections, "phase_inner1_mm":{n:phase_totals[n] for n in sorted(PHASE)},
            "main_inner1_ground_area_mm2":main, "violations":sorted(set(errors)),"pass":not errors}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    raw=args.board.read_bytes()
    rules=(HERE.parents[2]/"src/layer-routing-policy.json").read_bytes()
    report=measure(json.loads(raw),json.loads(rules))
    report.update(board_sha256=hashlib.sha256(raw).hexdigest(),policy_sha256=hashlib.sha256(rules).hexdigest())
    args.output.write_text(json.dumps(report,indent=2)+"\n")
    print(*report["violations"],sep="\n")
    raise SystemExit(0 if report["pass"] else 1)
