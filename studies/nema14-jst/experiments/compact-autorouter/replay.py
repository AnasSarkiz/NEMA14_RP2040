"""Extract an exact router request, its saved response, or a measured candidate board."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case")
    parser.add_argument("kind", choices=["input", "output", "board"])
    parser.add_argument("destination", type=Path)
    parser.add_argument("--control", type=Path, help="Exact control Circuit JSON, required to reconstruct a board")
    args = parser.parse_args()
    summary = json.loads((HERE / "results.json").read_bytes())
    archive_name = "routing-evidence.zip"
    if args.case not in summary["evidence"] and args.case not in summary["runs"]:
        summary = json.loads((HERE / "continued-results.json").read_bytes())
        if args.case not in summary["evidence"]:
            parser.error(f"Unknown measured case {args.case}")
        archive_name = "continued-routing.zip"
    with ZipFile(HERE / archive_name) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        def verified(name):
            data = archive.read(name)
            if digest(data) != manifest[name]:
                raise ValueError(f"Archive checksum mismatch for {name}")
            return data
        if args.kind == "board":
            if args.control is None:
                parser.error("Pass --control with the exact control board")
            control = args.control.read_bytes()
            if digest(control) != summary["control_board_sha256"]:
                raise ValueError("Control board does not match the recorded commit")
            rows = json.loads(control)
            delta = json.loads(verified(f"boards/{args.case}.delta.json"))
            result = [rows[row] if isinstance(row, int) else row for row in delta]
            data = json.dumps(result, separators=(",", ":")).encode()
            if digest(data) != summary["evidence"][args.case]["board_sha256"]:
                raise ValueError("Reconstructed board differs from the board measured in KiCad and Gerbers")
        else:
            data = verified(f"cases/{args.case}/{args.kind}.srj.json")
    args.destination.write_bytes(data)
    print(digest(data), args.destination)

if __name__ == "__main__":
    main()
