"""Measure each explicit return path independently of the ambient ground plane."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from shapely.geometry import LineString, Point, Polygon, box

args = argparse.ArgumentParser(description=__doc__)
args.add_argument("board", type=Path)
args.add_argument("result", type=Path)
opt = args.parse_args()
here = Path(__file__).resolve().parent
data = opt.board.read_bytes()
assert hashlib.sha256(data).hexdigest() in {json.loads((here / path).read_text())["trialBoardSha256"] for path in ("candidate.json", "four-fill/delta.json", "phase-b-pickoffs/delta.json", "phase-b-power/delta.json")}
board = json.loads(data)
rows = lambda t: [r for r in board if r["type"] == t]
owners = {r["source_component_id"]:r["name"] for r in rows("source_component")}
signals = {r["source_port_id"]:(owners[r["source_component_id"]],r["name"]) for r in rows("source_port")}
ports = {signals[r["source_port_id"]]:r for r in rows("pcb_port")}
ep = ports["U_DRV","EP"]
pad = next(r for r in rows("pcb_smtpad") if r.get("pcb_port_id") == ep["pcb_port_id"])
ep_land = box(pad["x"]-pad["width"]/2,pad["y"]-pad["height"]/2,pad["x"]+pad["width"]/2,pad["y"]+pad["height"]/2)
ground = next(n["subcircuit_connectivity_map_key"] for n in rows("source_net") if n["name"]=="GND")
plane = next(p["brep_shape"] for p in rows("pcb_copper_pour") if p["layer"]=="inner1" and p["subcircuit_connectivity_map_key"]==ground)
ring = lambda r: [(v["x"],v["y"])for v in r["vertices"]]
ground_plane = Polygon(ring(plane["outer_ring"]),[ring(h) for h in plane["inner_rings"]])
reservations = json.loads((here / "reservation.json").read_text())["return_corridors"]
measured = []
shapes = []
for row in reservations:
    nets = [t for t in rows("pcb_trace") if t.get("subcircuit_connectivity_map_key")==ground]
    traces = []
    for layer, points in [("top",row["top_stub"]),("inner1",row["inner1_path"])]:
        hits = [t for t in nets if all(p["layer"]==layer and p["width"]==.60 for p in t["route"])
                and len(t["route"])==len(points)
                and all(math.dist((p["x"],p["y"]),xy)<1e-6 for p,xy in zip(t["route"],points))]
        assert len(hits)==1
        traces.append(LineString(points))
    vias=[]
    for xy in row["via_centers"]:
        hits=[v for v in rows("pcb_via") if math.dist((v["x"],v["y"]),xy)<1e-6 and v.get("subcircuit_connectivity_map_key")==ground]
        assert len(hits)==1 and hits[0]["outer_diameter"]==.45 and hits[0]["hole_diameter"]==.30
        assert set(hits[0]["layers"])=={"top","inner1","inner2","bottom"}
        center=Point(*xy)
        vias.append(center.buffer(.225,quad_segs=128).difference(center.buffer(.15,quad_segs=128)))
    source_port = ports[tuple(row["source"].split("."))]["pcb_port_id"]
    assert source_port == row["source_pcb_port_id"]
    land, = [p for p in rows("pcb_smtpad") if p.get("pcb_port_id") == source_port]
    assert land["shape"] == "rect" and land["layer"] == "top"
    shunt_land = box(land["x"] - land["width"]/2, land["y"] - land["height"]/2,
                     land["x"] + land["width"]/2, land["y"] + land["height"]/2)
    land_margin = shunt_land.boundary.distance(Point(*row["via_centers"][0])) - .225
    assert shunt_land.covers(vias[0]) and land_margin >= .025 - 1e-6
    assert vias[1].difference(ep_land).area<1e-9
    assert traces[0].buffer(.30).intersection(vias[0]).area>0
    assert all(traces[1].buffer(.30).intersection(h).area>0 for h in vias)
    shared=traces[1].buffer(.30).intersection(ground_plane).difference(ep_land).area
    assert shared<1e-9 and ground_plane.intersection(vias[1]).area>0
    assert vias[0].intersection(ground_plane).area<1e-9
    length=sum(line.length for line in traces)
    assert length<=5 and abs(length-row["path_length_mm"])<1e-6
    measured.append(dict(source=row["source"],length_mm=length,width_mm=.60,shunt_annulus_to_land_edge_mm=land_margin,
                         direct_strip_to_ground_plane_outside_ep_mm2=shared))
    shapes.append(traces)
for i in (0,1):
    assert shapes[0][i].buffer(.30).intersection(shapes[1][i].buffer(.30)).difference(ep_land).area<1e-9
opt.result.write_text(json.dumps(measured, indent=2)+"\n")
