"""Apply the shorter motor winding to the driver-side trial produced by replay.py."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil

import pcbnew as pcb

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("driver_trial", type=Path, help="Path to the driver-side trial compact.kicad_pcb")
parser.add_argument("output", type=Path)
parser.add_argument("--cut-load-via", action="store_true")
args = parser.parse_args()
data = json.loads(Path(__file__).with_name("short-load.json").read_bytes())
board = pcb.LoadBoard(str(args.driver_trial))
net_codes = {t.GetNetname(): t.GetNetCode() for t in board.GetTracks()}


def xy(v):
    return [round(pcb.ToMM(v.x) - 100, 6), round(100 - pcb.ToMM(v.y), 6)]


def vector(point):
    return pcb.VECTOR2I(round((100 + point[0]) * 1_000_000), round((100 - point[1]) * 1_000_000))


def encode(row):
    return json.dumps(row, separators=(",", ":"))


def copper():
    result = {}
    for item in board.GetTracks():
        if isinstance(item, pcb.PCB_VIA):
            row = [item.GetNetname(), "via", pcb.ToMM(item.GetWidth(pcb.F_Cu)),
                   pcb.ToMM(item.GetDrillValue()), xy(item.GetPosition())]
        else:
            row = [item.GetNetname(), item.GetLayerName(), pcb.ToMM(item.GetWidth()),
                   *sorted((xy(item.GetStart()), xy(item.GetEnd())))]
        key = encode(row)
        assert key not in result
        result[key] = item
    return result


def digest(signatures):
    return hashlib.sha256(encode(sorted(signatures)).encode()).hexdigest()


items = copper()
assert digest(items) == data["driver_trial_copper_sha256"], "Unexpected input copper"
for row in data["remove"]:
    board.Remove(items[encode(row)])

for part in data["revise_parts"]:
    fp = board.FindFootprintByReference(part["name"])
    assert fp.GetLayer() == pcb.B_Cu
    fp.SetOrientationDegrees(part["kicad_angle"])
    fp.SetPosition(vector(part["center"]))
    for pad in fp.Pads():
        if pad.GetNumber():
            wanted = part["pins"][pad.GetNumber()]
            assert pad.GetNetname() == wanted["net"]
            assert math.dist(xy(pad.GetPosition()), wanted["pos"]) < .000003

created = []
for net, layer, width, a, b in data["add"]:
    if layer == "via":
        entry = pcb.PCB_VIA(board)
        entry.SetViaType(pcb.VIATYPE_THROUGH)
        entry.SetPosition(vector(b))
        entry.SetWidth(pcb.FromMM(width))
        entry.SetDrill(pcb.FromMM(a))
    else:
        entry = pcb.PCB_TRACK(board)
        entry.SetLayer(board.GetLayerID(layer))
        entry.SetStart(vector(a))
        entry.SetEnd(vector(b))
        entry.SetWidth(pcb.FromMM(width))
    created.append(entry)
    board.Add(entry)
    entry.SetNetCode(net_codes[net])

result = copper()
assert digest(result) == data["result_copper_sha256"]
if args.cut_load_via:
    cut = ["B_PLUS", "via", .6, .3, data["cut_via"]]
    board.Remove(result[encode(cut)])

args.output.mkdir()
shutil.copyfile(args.driver_trial.with_suffix(".kicad_pro"), args.output / "compact.kicad_pro")
pcb.SaveBoard(str(args.output / "compact.kicad_pcb"), board)
