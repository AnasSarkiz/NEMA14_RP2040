"""Run secondary DRC on the compact board and project emitted by the pinned converter.

Run from studies/nema14-jst. The output directory holds review files and both
complete KiCad DRC reports. Existing manufacturing/project files are never read.
"""
import argparse
from collections import Counter
import hashlib
import json
import shutil
from pathlib import Path
import subprocess


EXPORT = """
import { CircuitJsonToKicadPcbConverter, CircuitJsonToKicadProConverter } from "circuit-json-to-kicad"
const [boardPath, output] = process.argv.slice(-2)
const board = await Bun.file(boardPath).json()
const pcb = new CircuitJsonToKicadPcbConverter(board)
const project = new CircuitJsonToKicadProConverter(board, {
  projectName: "compact", schematicFilename: "compact.kicad_sch", pcbFilename: "compact.kicad_pcb",
})
for (const [converter, suffix] of [[pcb, "kicad_pcb"], [project, "kicad_pro"]]) {
  converter.runUntilFinished()
  await Bun.write(output + "/compact." + suffix, converter.getOutputString())
}
"""


def run_drc(directory, refill):
    path = directory / ("refilled.json" if refill else "as-exported.json")
    command = ["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--exit-code-violations"]
    if refill:
        command.append("--refill-zones")
    result = subprocess.run([*command, "-o", str(path), str(directory / "compact.kicad_pcb")])
    # KiCad returns 5 for a completed check that found violations.
    if result.returncode not in (0, 5):
        result.check_returncode()
    result = json.loads(path.read_text())
    counts = {}
    for severity in ("error", "warning"):
        counts[severity] = dict(sorted(Counter(
            row["type"] for row in result["violations"] if row["severity"] == severity
        ).items()))
    return {
        "kicad_version": result["kicad_version"],
        "reported_shorting_items": sum(row["type"] == "shorting_items" for row in result["violations"]),
        "unconnected_items": len(result["unconnected_items"]),
        "findings": counts,
        "keepout_examples": sorted(
            [item["description"] for item in row["items"]]
            for row in result["violations"] if row["type"] == "items_not_allowed"
        ),
        "edge_rule_example": next(
            (row["description"] for row in result["violations"] if row["type"] == "copper_edge_clearance"), None
        ),
    }


def compare_source_edge(directory, source_rule):
    diagnostic = directory / "authored-edge"
    diagnostic.mkdir()
    pcb = "compact.kicad_pcb"
    shutil.copyfile(directory / pcb, diagnostic / pcb)
    project = json.loads((directory / "compact.kicad_pro").read_text())
    rules = project["board"]["design_settings"]["rules"]
    previous = rules.get("min_copper_edge_clearance")
    rules["min_copper_edge_clearance"] = source_rule
    (diagnostic / "compact.kicad_pro").write_text(json.dumps(project, indent=2) + "\n")
    result = {
        "previous_project_rule_mm": previous,
        "authored_rule_mm": source_rule,
        "as_exported": run_drc(diagnostic, False),
        "refilled": run_drc(diagnostic, True),
    }
    original = (directory / pcb).read_bytes()
    if (diagnostic / pcb).read_bytes() != original:
        raise ValueError("The diagnostic changed the emitted PCB geometry")
    result["identical_pcb_sha256"] = hashlib.sha256(original).hexdigest()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("new_output_directory", type=Path)
    parser.add_argument("--compare-source-edge", action="store_true", help="Also check an identical PCB with its authored edge rule")
    args = parser.parse_args()
    output = args.new_output_directory.resolve()
    output.mkdir(parents=True, exist_ok=False)
    source = Path("mechanical/compact/board.circuit.json")
    subprocess.run(["bun", "-e", EXPORT, str(source.resolve()), str(output)], check=True)
    project = json.loads((output / "compact.kicad_pro").read_text())
    board = next(row for row in json.loads(source.read_text()) if row["type"] == "pcb_board")
    report = {
        "board_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "converter": json.loads(Path("node_modules/circuit-json-to-kicad/package.json").read_text())["version"],
        "source_edge_clearance_mm": board["min_board_edge_clearance"],
        "exported_rules": project["board"]["design_settings"]["rules"],
        "as_exported": run_drc(output, False), "refilled": run_drc(output, True),
        "scope": "Review of the emitted KiCad PCB and project with their own rules. Counts reflect KiCad reporting limits.",
    }
    if args.compare_source_edge:
        report["authored_edge_control"] = compare_source_edge(output, board["min_board_edge_clearance"])
    (output / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
    return int(any(report[k]["unconnected_items"] or any(report[k]["findings"].values()) for k in ("as_exported", "refilled")))


if __name__ == "__main__":
    raise SystemExit(main())
