"""Rebuild an isolated routing trial with the checkpoint's native controller entry point."""
import argparse
import gzip
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

TRIALS = Path(__file__).resolve().parent
CHECKPOINT = TRIALS.parent
SOURCE_COPPER_SHA256 = "a0ece2f02c993ce42d340fbf9727f6e680cc7206e45d8224069bdc62457ac4a7"


def update_plane(copper, trial):
    """Cut antipads for the added barrels and the first-inner trace changes."""
    cuts = [
        Point(via["at"]).buffer(via["outer"] / 2 + 0.159, quad_segs=56)
        for via in trial["add_vias"]
    ]
    for index in trial["first_inner_changes"]:
        trace = copper["tracks"][index]
        assert trace["layer"] == "inner1"
        cuts.append(LineString(trace["points"]).buffer(trace["width"] / 2 + 0.159, quad_segs=56))
    clip_plane(copper, cuts)


def clip_plane(copper, cuts):
    original = unary_union([Polygon(p["outer"], p["holes"]) for p in copper["plane"]])
    clipped = original.difference(unary_union(cuts))
    barrels = [Point(v["at"]).buffer(v["outer"] / 2 - 0.002, quad_segs=20)
               for v in copper["vias"] if v["net"] == "GND"]
    copper["plane"] = [
        {"layer": "inner1", "outer": list(p.exterior.coords)[:-1],
         "holes": [list(h.coords)[:-1] for h in p.interiors]}
        for p in getattr(clipped, "geoms", [clipped])
        if any(p.intersects(barrel) for barrel in barrels)
    ]


def apply_changes(copper, poses, trial):
    for part, pose in trial["placements"].items():
        poses[part] = {**poses.get(part, {}), **pose}
    for index, track in trial["replace_tracks"].items():
        copper["tracks"][int(index)] = track
    for index in sorted(trial.get("remove_tracks", []), reverse=True):
        del copper["tracks"][index]
    for index in sorted(trial.get("remove_vias", []), reverse=True):
        del copper["vias"][index]
    for index, via in trial.get("replace_vias", {}).items():
        copper["vias"][int(index)] = via
    copper["tracks"].extend(trial["add_tracks"])
    copper["vias"].extend(trial["add_vias"])
    copper["inputDigest"] = trial["placement_input_digest"]
    if "phase_b_stencil_via" in trial:
        copper["phaseBStencilVia"] = trial["phase_b_stencil_via"]
    if trial.get("first_inner_changes") or trial.get("cut_added_via_antipads"):
        update_plane(copper, trial)
    if trial.get("restore_first_inner"):
        original = unary_union([Polygon(p["outer"], p["holes"]) for p in copper["plane"]])
        restored = original.union(unary_union([Polygon(p["outer"], p["holes"]) for p in trial["restore_first_inner"]]))
        copper["plane"] = [
            {"layer": "inner1", "outer": list(p.exterior.coords)[:-1],
             "holes": [list(h.coords)[:-1] for h in p.interiors]}
            for p in getattr(restored, "geoms", [restored])
        ]
    # Apply local antipads in their original order to reproduce the measured polygon.
    for group in trial.get("local_plane_cuts", []):
        cuts = []
        for index in group.get("vias", []):
            via = copper["vias"][index]
            cuts.append(Point(via["at"]).buffer(via["outer"] / 2 + group["clearance_mm"],
                                                quad_segs=group["quad_segments"]))
        for span in group.get("tracks", []):
            track = copper["tracks"][span["index"]]
            assert track["layer"] == "inner1"
            segment = LineString(track["points"][span["first_point"]:])
            cuts.append(segment.buffer(track["width"] / 2 + group["clearance_mm"],
                                       quad_segs=group["quad_segments"]))
        clip_plane(copper, cuts)


def replay(name, output):
    trial = json.loads((TRIALS / f"{name}.json").read_bytes())
    raw = (CHECKPOINT / "conditional-copper.json.gz").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_COPPER_SHA256:
        raise ValueError("Trial requires the original 264-via control copper")
    copper = json.loads(gzip.decompress(raw))
    poses = json.loads((CHECKPOINT / "placement-overrides.json").read_bytes())
    chain = [trial]
    seen = {name}
    while parent := chain[-1].get("base_trial"):
        if parent in seen:
            raise ValueError(f"Cyclic trial dependency: {parent}")
        seen.add(parent)
        chain.append(json.loads((TRIALS / f"{parent}.json").read_bytes()))
    probe_labels = None
    outlines = set()
    for changes in reversed(chain):
        apply_changes(copper, poses, changes)
        outlines.update(changes.get("assembly_outlines", []))
        if filename := changes.get("probe_labels_file"):
            if Path(filename).name != filename:
                raise ValueError("Probe labels must be a trial-local file")
            probe_labels = TRIALS / filename

    # The checkpoint uses relative imports for the native PCB, schematic and stencil.
    with tempfile.TemporaryDirectory(dir=CHECKPOINT.parent) as scratch:
        directory = Path(scratch)
        shutil.copy2(CHECKPOINT / "build.ts", directory / "build.ts")
        (directory / "placement-overrides.json").write_text(json.dumps(poses))
        (directory / "conditional-copper.json.gz").write_bytes(gzip.compress(json.dumps(copper).encode(), mtime=0))
        if probe_labels:
            shutil.copy2(probe_labels, directory / "bottom-probe-labels.json")
        if outlines:
            (directory / "assembly-outlines.json").write_text(json.dumps(sorted(outlines)))
        board = directory / "trial.circuit.json"
        options = ["--conditional-fill"]
        if any(changes.get("drawing_usb_shell_slots") for changes in chain):
            options.append("--drawing-usb-shell-slots")
        if trial.get("usb_port_legends"):
            options.append("--usb-port-legends")
        subprocess.run(["bun", str(directory / "build.ts"), str(board), *options], check=True)
        result = board.read_bytes()
    digest = hashlib.sha256(result).hexdigest()
    if digest != trial["source_board_sha256"]:
        raise ValueError(f"Native board differs from the measured trial: {digest}")
    with output.open("xb") as stream:
        stream.write(result)
    print(f"{name} rebuilt at {digest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trial", choices=("usb-dp", "driver-bypass", "usb-step", "flash-bus", "flash-return", "flash-bottom", "direction-plane", "driver-local-bypass", "usb-flow", "mcu-io-supply", "usb-supply-bank", "usb-esd-feed", "dir-breakout", "usb-flash-initial", "usb-flash-vias", "usb-flash-pd-return", "usb-flash-breakout", "dir-probe-pair", "vref-pd-copper", "ground-rail-return", "shunt-pair-pad-escape", "ground-shunt-pair", "perimeter-ground", "usb-shell-slots", "signal-via-escapes"))
    parser.add_argument("output", type=Path, help="new Circuit JSON output file")
    args = parser.parse_args()
    replay(args.trial, args.output)
