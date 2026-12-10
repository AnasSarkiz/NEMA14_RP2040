"""Verify that the plotted D+ signal passes through opposite USB protector pads."""
import argparse
import json
import runpy
from pathlib import Path

from shapely.geometry import LineString, Point


def verify(board, plots):
    elements = json.loads(board.read_bytes())
    components = {e["source_component_id"]: e["name"] for e in elements if e["type"] == "source_component"}
    ports = {e["source_port_id"]: components[e["source_component_id"]] + "." + e["name"]
             for e in elements if e["type"] == "source_port"}
    positions = {ports[e["source_port_id"]]: Point(e["x"], e["y"])
                 for e in elements if e["type"] == "pcb_port"}
    source = ["J_DATA.DP1", "J_DATA.DP2", "U_ESD.DP2"]
    load = ["U_ESD.DP1", "R_DP.pin2"]
    reader = Path(__file__).resolve().parents[2] / "compact-locality-routing/check-usb-bypass.py"
    foil = runpy.run_path(str(reader))["artwork"](plots / "F_Cu.gbr")
    signal, = [p for p in foil.geoms if p.covers(positions[source[0]])]
    if not all(signal.covers(positions[pin]) for pin in source + load):
        raise ValueError("Top Gerber does not connect all five D+ terminals")

    # Interrupt only the 0.20 mm bridge between the centres of the protector pads.
    a, b = (positions[pin] for pin in ("U_ESD.DP1", "U_ESD.DP2"))
    span = a.distance(b)
    mid = LineString([a, b]).interpolate(0.5, normalized=True)
    nx, ny = -(b.y - a.y) / span, (b.x - a.x) / span
    cut = LineString([(mid.x - 0.13 * nx, mid.y - 0.13 * ny),
                      (mid.x + 0.13 * nx, mid.y + 0.13 * ny)]).buffer(0.01)
    residual = signal.difference(cut)
    pieces = list(getattr(residual, "geoms", [residual]))
    for group, other in ((source, load), (load, source)):
        matches = [p for p in pieces if all(p.covers(positions[k]) for k in group)]
        if len(matches) != 1 or any(matches[0].covers(positions[k]) for k in other):
            raise ValueError("Plotted D+ copper bypasses the intended ESD bridge or splits a required side")
    print("Plotted D+ bridge separates both connector terminals from the series resistor at opposite ESD pads.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("plots", type=Path)
    args = parser.parse_args()
    verify(args.board, args.plots)
