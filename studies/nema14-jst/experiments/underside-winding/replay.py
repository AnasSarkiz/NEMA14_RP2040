"""Build the isolated NEMA14 JST underside-winding trial in a new directory."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil

import pcbnew as pcb

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("compact_pcb", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--load-winding", action="store_true", help="Also route shunt pin 2 to the JST and reconnect ground.")
parser.add_argument("--omit", choices=("winding", "rail", "load-via"))
args = parser.parse_args()
if args.omit == "load-via" and not args.load_winding:
    parser.error("--omit load-via requires --load-winding")
edits = json.loads(Path(__file__).with_name("geometry.json").read_bytes())
board = pcb.LoadBoard(str(args.compact_pcb))
footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}
tracks = list(board.GetTracks())
net_codes = {track.GetNetname(): track.GetNetCode() for track in tracks}


def position(vector):
    return (round(pcb.ToMM(vector.x) - 100, 6), round(100 - pcb.ToMM(vector.y), 6))


def vector(point):
    return pcb.VECTOR2I(pcb.FromMM(100 + point[0]), pcb.FromMM(100 - point[1]))


for part in edits["parts"]:
    footprint = footprints[part["ref"]]
    if footprint.GetLayer() != pcb.B_Cu:
        footprint.Flip(footprint.GetPosition(), pcb.FLIP_DIRECTION_LEFT_RIGHT)
    footprint.SetOrientationDegrees(part["kicad_angle"])
    footprint.SetPosition(vector(part["center"]))
    terminals = {p.GetNumber(): position(p.GetPosition()) for p in footprint.Pads() if p.GetNumber()}
    assert terminals.keys() == part["pins"].keys()
    assert all(math.dist(point, part["pins"][pin]) < .000002 for pin, point in terminals.items())

via = edits["move_ground_via"]
matches = [t for t in tracks if isinstance(t, pcb.PCB_VIA) and t.GetNetname() == "GND"
           and position(t.GetPosition()) == tuple(via["from"])]
assert len(matches) == 1
assert matches[0].GetWidth(pcb.F_Cu) == pcb.FromMM(via["diameter"])
assert matches[0].GetDrillValue() == pcb.FromMM(via["drill"])
matches[0].SetPosition(vector(via["to"]))

for old in edits["remove_tracks"]:
    ends = {tuple(old["a"]), tuple(old["b"])}
    matches = [t for t in tracks if not isinstance(t, pcb.PCB_VIA)
               and t.GetNetname() == old["n"] and t.GetLayer() == board.GetLayerID(old["layer"])
               and t.GetWidth() == pcb.FromMM(2 * old["r"])
               and {position(t.GetStart()), position(t.GetEnd())} == ends]
    assert len(matches) == 1
    board.Remove(matches[0])

if args.load_winding:
    load = json.loads(Path(__file__).with_name("load-winding.json").read_bytes())
    sense = load["remove_sense_tracks"]
    selected = [t for t in board.GetTracks() if not isinstance(t, pcb.PCB_VIA)
                and t.GetNetname() == sense["net"] and t.GetWidth() == pcb.FromMM(sense["width"])]
    signatures = sorted([t.GetLayerName(), *sorted((position(t.GetStart()), position(t.GetEnd())))]
                        for t in selected)
    encoded = json.dumps(signatures, separators=(",", ":")).encode()
    assert len(selected) == sense["count"]
    assert hashlib.sha256(encoded).hexdigest() == sense["sha256"]
    for point in load["remove_sense_vias"]:
        matches = [t for t in board.GetTracks() if isinstance(t, pcb.PCB_VIA)
                   and t.GetNetname() == sense["net"] and position(t.GetPosition()) == tuple(point)]
        assert len(matches) == 1
        assert matches[0].GetWidth(pcb.F_Cu) == pcb.FromMM(.60)
        assert matches[0].GetDrillValue() == pcb.FromMM(.30)
        selected.extend(matches)
    gate = load["remove_gate_track"]
    ends = {tuple(point) for point in gate["points"]}
    matches = [t for t in board.GetTracks() if not isinstance(t, pcb.PCB_VIA)
               and t.GetNetname() == gate["net"] and t.GetLayerName() == gate["layer"]
               and t.GetWidth() == pcb.FromMM(gate["width"])
               and {position(t.GetStart()), position(t.GetEnd())} == ends]
    assert len(matches) == 1
    for track in selected + matches:
        board.Remove(track)
    edits["add_tracks"].extend(load["add_tracks"])

created = []
for route in edits["add_tracks"]:
    if args.omit and route.get("id") == args.omit:
        continue
    for start, end in zip(route["points"], route["points"][1:]):
        track = pcb.PCB_TRACK(board)
        created.append(track)
        track.SetStart(vector(start))
        track.SetEnd(vector(end))
        track.SetLayer(board.GetLayerID(route["layer"]))
        track.SetWidth(pcb.FromMM(route["width"]))
        board.Add(track)
        track.SetNetCode(net_codes[route["net"]])

if args.load_winding:
    barrels = load["add_vias"]
    for i, point in enumerate(barrels["points"]):
        if args.omit == "load-via" and i == 1:
            continue
        via = pcb.PCB_VIA(board)
        created.append(via)
        via.SetViaType(pcb.VIATYPE_THROUGH)
        via.SetPosition(vector(point))
        via.SetWidth(pcb.FromMM(barrels["diameter"]))
        via.SetDrill(pcb.FromMM(barrels["drill"]))
        board.Add(via)
        via.SetNetCode(net_codes[barrels["net"]])

args.output.mkdir()
shutil.copyfile(args.compact_pcb.with_suffix(".kicad_pro"), args.output / "compact.kicad_pro")
pcb.SaveBoard(str(args.output / "compact.kicad_pcb"), board)
