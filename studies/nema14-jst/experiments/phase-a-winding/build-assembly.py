"""Build the NEMA14 JST review assembly from the routed PCB and the parameterized closed lid."""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import trimesh


def assemble(board, mechanical, destination):
    records = json.loads(board.read_bytes())
    if any(e.get("source_component_id", "").startswith("compact_mechanical_") for e in records):
        raise ValueError("Supply the routed PCB without duplicated mechanical bodies")
    reference = json.loads((mechanical / "assembly.circuit.json").read_bytes())
    bodies = [e for e in reference if e.get("source_component_id", "").startswith("compact_mechanical_")]
    assert len(bodies) == 30 and sum(e["type"] == "cad_component" for e in bodies) == 15
    lid, = [e for e in bodies if e.get("cad_component_id") == "compact_mechanical_lid_cad"]
    with tempfile.TemporaryDirectory() as work:
        stl = Path(work) / "lid.stl"
        subprocess.run(["openscad", "--export-format", "binstl", "-D", 'mode="lid"',
                        "-D", "phase_a_winding=true", "-o", str(stl), str(mechanical / "assembly.scad")], check=True)
        mesh = trimesh.load_mesh(stl)
    assert mesh.is_watertight and mesh.is_volume
    # The enclosure generator uses receiver Z=0. The native PCB uses its stack centre as Z=0.
    triangles = mesh.triangles.copy()
    triangles[:, :, 2] -= 7.1
    lid["model_jscad"]["shape"]["polygons"] = [{"vertices": t.tolist()} for t in triangles]
    destination.write_text(json.dumps(records + bodies, separators=(",", ":")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--mechanical", type=Path, default=Path(__file__).resolve().parents[2] / "mechanical/compact")
    args = parser.parse_args()
    assemble(args.board, args.mechanical, args.destination)
