"""Replay the measured inboard trial on an isolated copy of the compact KiCad export."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import shutil

import pcbnew as k


DATA = Path(__file__).with_name("routing.json")
ORIGIN = 100.0


def point(position):
    return (round(k.ToMM(position.x) - ORIGIN, 6), round(ORIGIN - k.ToMM(position.y), 6))


def vector(x, y):
    return k.VECTOR2I(k.FromMM(round(ORIGIN + x, 6)), k.FromMM(round(ORIGIN - y, 6)))


def copper_key(board, item):
    if isinstance(item, k.PCB_VIA):
        return ("via", item.GetNetname(), *point(item.GetPosition()),
                k.ToMM(item.GetWidth(k.F_Cu)), k.ToMM(item.GetDrillValue()),
                board.GetLayerName(item.TopLayer()), board.GetLayerName(item.BottomLayer()))
    if item.Type() != k.PCB_TRACE_T:
        raise ValueError("This measured fixture contains only straight tracks and through vias")
    first, last = sorted([point(item.GetStart()), point(item.GetEnd())])
    return ("track", item.GetNetname(), board.GetLayerName(item.GetLayer()),
            k.ToMM(item.GetWidth()), *first, *last)


def geometry_digest(board):
    copper = sorted(copper_key(board, item) for item in board.GetTracks())
    pins = sorted((fp.GetReference(), pad.GetNumber(), pad.GetNetname(), *point(pad.GetPosition()),
                   pad.GetLayer(), pad.GetSize().x, pad.GetSize().y)
                  for fp in board.GetFootprints() for pad in fp.Pads())
    return hashlib.sha256(json.dumps([copper, pins], separators=(",", ":")).encode()).hexdigest()


def apply_trial(board, data):
    if geometry_digest(board) != data["before_geometry_sha256"]:
        raise ValueError("The input tracks, vias or lands differ from the measured compact board")
    inventory = defaultdict(list)
    nets = {}
    for item in board.GetTracks():
        inventory[copper_key(board, item)].append(item)
        nets[item.GetNetname()] = item.GetNetCode()

    added = []
    for row in data["remove"]:
        item = inventory[tuple(row)].pop()
        board.Delete(item)
    for name, placement in data["footprints"].items():
        fp = board.FindFootprintByReference(name)
        layer = board.GetLayerID(placement["layer"])
        if fp.GetLayer() != layer:
            fp.Flip(fp.GetPosition(), k.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetOrientationDegrees(placement["kicad_angle_degrees"])
        fp.SetPosition(vector(*placement["center_mm"]))
    for row in data["add"]:
        kind, net, *values = row
        if kind == "track":
            layer, width, ax, ay, bx, by = values
            item = k.PCB_TRACK(board)
            item.SetLayer(board.GetLayerID(layer))
            item.SetWidth(k.FromMM(width))
            item.SetStart(vector(ax, ay))
            item.SetEnd(vector(bx, by))
        elif kind == "via":
            x, y, diameter, drill, first, last = values
            if (first, last) != ("F.Cu", "B.Cu"):
                raise ValueError("Expected a through via")
            item = k.PCB_VIA(board)
            item.SetViaType(k.VIATYPE_THROUGH)
            item.SetPosition(vector(x, y))
            item.SetWidth(k.FromMM(diameter))
            item.SetDrill(k.FromMM(drill))
        else:
            raise ValueError(f"Unknown copper item {kind}")
        board.Add(item)
        item.SetNetCode(nets[net])
        added.append(item)
    return added


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_board", type=Path)
    parser.add_argument("output_directory", type=Path, help="A new directory for the board and its matching project")
    args = parser.parse_args()
    source = args.input_board.resolve(strict=True)
    project = source.with_suffix(".kicad_pro").resolve(strict=True)
    data = json.loads(DATA.read_text())
    board = k.LoadBoard(str(source))
    added = apply_trial(board, data)
    if geometry_digest(board) != data["after_geometry_sha256"]:
        raise ValueError("Trial lands or copper failed their geometry check")
    args.output_directory.mkdir(parents=True, exist_ok=False)
    output = args.output_directory / "compact.kicad_pcb"
    k.SaveBoard(str(output), board)
    shutil.copyfile(project, output.with_suffix(".kicad_pro"))
    if geometry_digest(k.LoadBoard(str(output))) != data["after_geometry_sha256"]:
        raise ValueError("Saved board differs from the verified trial")
    print(f"Replayed {len(data['remove'])} removals and {len(added)} additions in {output}")


if __name__ == "__main__":
    main()
