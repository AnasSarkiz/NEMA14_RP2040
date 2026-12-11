"""Check the 55 reviewed ground barrels against the freshly plotted power trial."""
import argparse
import itertools
import json
import runpy
from pathlib import Path


def verify(board, plots, expected):
    reference = json.loads(expected.read_bytes())["ground_reference"]
    reader = runpy.run_path(str(Path(__file__).with_name("compare-ground.py")))
    sites = reader["ground_sites"](board)
    names = reference["sites"]
    if len(names) != 55 or len(set(names)) != len(names) or not set(names) <= sites.keys():
        raise ValueError("Missing or duplicated original ground via witness")
    actual = reader["measured_pairs"](sites, plots, names)
    for width in reader["WIDTHS"]:
        for metal in ("inner1", "inner1_plus_top"):
            groups = reference["groups"][str(float(width))][metal]
            required = {tuple(sorted((names[a], names[b])))
                        for group in groups for a, b in itertools.combinations(group, 2)}
            lost = required - actual[width][metal]
            if lost:
                raise ValueError(f"{metal} lost {len(lost)} witness pairs at {width:.2f} mm")
            print(f"{metal} retains {len(required)} original witness pairs at {width:.2f} mm")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("board", "plots", "expected"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    verify(args.board, args.plots, args.expected)
