"""Build the two-shunt experiment without modifying the compact board source."""
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(base, delta, output):
    if digest(base / "copper.json") != delta["parent_copper_sha256"]:
        raise ValueError("The base copper changed. Review the routing delta against the new board.")
    copper = json.loads((base / "copper.json").read_bytes())
    for change in delta["replacements"]:
        track = copper["tracks"][change["index"]]
        if (track["net"], track["layer"]) != (change["net"], change["layer"]):
            raise ValueError(f"Unexpected track at index {change['index']}")
        track["points"] = change["points"]
    copper["tracks"].extend(delta["added_tracks"])
    copper["vias"].extend(delta["added_vias"])
    # The compact fixture resolves its positions, copper and TSX imports relative to its file.
    with tempfile.TemporaryDirectory(dir=base.parent, prefix="paired-shunt-replay-") as directory:
        fixture = Path(directory)
        for filename in ("build.ts", "positions.json"):
            shutil.copyfile(base / filename, fixture / filename)
        (fixture / "copper.json").write_text(json.dumps(copper, separators=(",", ":")))
        board = fixture / "trial.circuit.json"
        subprocess.run(["bun", str(fixture / "build.ts"), str(board)], cwd=base.parent.parent, check=True)
        if digest(board) != delta["candidate_board_sha256"]:
            raise ValueError("Rebuilt Circuit JSON differs from the plotted experiment.")
        shutil.copyfile(board, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--base", type=Path, default=HERE.parent / "compact-locality-routing")
    args = parser.parse_args()
    build(args.base.resolve(), json.loads((HERE / "delta.json").read_bytes()), args.output.resolve())
