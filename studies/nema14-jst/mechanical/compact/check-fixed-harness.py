"""Screen a constant-length lead between a fixed motor exit and the moving JST housing.

Run from the compact study with the exact routed Circuit JSON as the sole argument.
Lengths are in mm. The two arcs and common external tangent all lie in the plane
containing the two parallel exit axes. This is one family of service loops.
"""
import json
import math
import re
import sys
from pathlib import Path

here = Path(__file__).resolve().parent


def dimension(source, name):
    return float(re.search(r"\b" + name + r"\s*=\s*(-?[\d.]+)\s*;", source)[1])


def inspect_header(board):
    header = next(r for r in board if r["type"] == "source_component" and r["name"] == "J_MOTOR")
    assert header["manufacturer_part_number"] == "SM04B-SRSS-TB(LF)(SN)"
    owned = [r for r in board if r.get("source_component_id") == header["source_component_id"]]
    part = next(r for r in owned if r["type"] == "pcb_component")
    assert part["layer"] == "top" and part["insertion_direction"] == "from_right"
    ys = []
    for pin, net in enumerate(("A_PLUS", "A_MINUS", "B_PLUS", "B_MINUS"), 1):
        port = next(r for r in owned if r["type"] == "source_port" and r["pin_number"] == pin)
        assert port["name"] == net
        source_net = next(r for r in board if r["type"] == "source_net" and r["name"] == net)
        assert any(port["source_port_id"] in t.get("connected_source_port_ids", []) and
                   source_net["source_net_id"] in t.get("connected_source_net_ids", []) for t in board)
        land = next(r for r in board if r["type"] == "pcb_port" and r["source_port_id"] == port["source_port_id"])
        ys.append(land["y"])
    assert all(abs(b - a - 1) < .002 for a, b in zip(ys, ys[1:]))
    return ys


def main():
    board = json.loads(Path(sys.argv[1]).read_text())
    ys = inspect_header(board)
    model = (here / "harness-paths.scad").read_text()
    motor = (here / "motor.scad").read_text()
    radius = dimension(model, "bend_radius")
    straight = dimension(model, "straight_wire")
    housing = dimension(model, "jst_plug_length")
    back = dimension(model, "jst_back")
    grip_z = dimension(model, "grip_z")
    center_y = dimension(model, "jst_y")
    assert abs(sum(ys) / len(ys) - center_y) < .002
    exit_x = dimension(motor, "motor_side") / 2
    # The motor.scad turn starts at Z=-5. Keep that illustrative exit depth
    # but center the lead bundle laterally on the motor side as in Rev 2.
    exit_z = -5 - radius
    transverse = math.hypot(grip_z - exit_z, center_y)
    stroke = dimension(model, "withdrawal")

    # Project onto YZ. Each core traverses the straight line from its housing
    # exit to the motor exit in this view. Bounding the jaws for every X also
    # covers their straight approach. Spread only increases side clearance.
    service = (here / "service-motion.scad").read_text()
    wire = dimension(model, "wire_radius")
    dz = grip_z - exit_z
    jaw_outer_pad = 1.5
    def jaw_clearance(inner_y, half_height):
        return ((inner_y - jaw_outer_pad) * dz - abs(center_y) * half_height) / transverse - wire

    # The limits refer to the shoulder box, flat tip and handle hull in jaw_piece.
    # Fail if their geometry changes until the bounds are checked again.
    assert "translate([jst_back,2.15,-.5])cube([.6,.35,1.0])" in service
    assert "translate([jst_back-bite,2.5,-jaw_h/2])" in service
    assert "translate([jst_back+10,4,-1.6])cube([4,1.3,3.2])" in service
    assert "translate([jst_back-bite+5.6,2.5,-.6])" in service
    gaps = [jaw_clearance(2.15, .5), jaw_clearance(2.5, dimension(service, "jaw_h") / 2),
            jaw_clearance(2.5, 1.6)]
    assert min(gaps) > 0
    print("Conservative wire to shoulder / tip / handle gaps (mm):",
          [round(gap, 3) for gap in gaps])
    print("Adjacent insulated-core gap lower bound (mm):", round(dz / transverse - 2 * wire, 3))

    def total(t, tail):
        # From the plug, run straight, turn through theta, follow the tangent
        # between equal-radius circles, finish the turn to pi and reach the motor.
        dx = exit_x + tail - (back + t + straight)
        return housing + straight + math.pi * radius + math.hypot(dx, transverse - 2 * radius) + tail

    def solve(t, length):
        if total(t, 0) > length:
            return None
        lo, hi = 0., length
        for _ in range(55):
            mid = (lo + hi) / 2
            if total(t, mid) > length:
                hi = mid
            else:
                lo = mid
        tail = (lo + hi) / 2
        assert abs(total(t, tail) - length) < 1e-8
        # Maximum x occurs at one of the two arcs at a horizontal extremum.
        reach = max(back + t + straight, exit_x + tail) + radius
        return tail, reach

    print("Native pins 1-4 at PCB Y (mm):", [round(y, 4) for y in ys])
    print("Lead length includes the 5 mm housing. Assumed motor exit at", (exit_x, 0, exit_z))
    print("Travel / minimum total length / total length with 3 mm motor-end straight")
    for t in (0, stroke / 2, stroke):
        print(f"{t:5.1f} {total(t, 0):8.3f} {total(t, 3):8.3f}")
    print("Total length / seated and withdrawn motor-end straight / max X centerline over 101 poses")
    for length in (40, 50, 60):
        samples = [solve(stroke * i / 100, length) for i in range(101)]
        if any(p is None for p in samples):
            print(length, "infeasible in screened loop family")
        else:
            print(f"{length} {samples[0][0]:.3f} {samples[-1][0]:.3f} {max(p[1] for p in samples):.3f}")


if __name__ == "__main__":
    main()
