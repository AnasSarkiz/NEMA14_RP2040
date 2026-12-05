import { loadJscadPlan } from "circuit-json-to-gltf"
import { readFileSync, writeFileSync } from "node:fs"
import type { AnyCircuitElement } from "circuit-json"

const folder = "mechanical/compact/"
const read = (name: string) => JSON.parse(readFileSync(folder + name, "utf8"))
const assembly: AnyCircuitElement[] = read("assembly.circuit.json")
const board = read("board.circuit.json")
if (JSON.stringify(assembly.slice(0, board.length)) !== JSON.stringify(board))
  throw Error("Assembly electronics differ from the current PCB. Rebuild the assembly.")
const meshes = []
for (const element of assembly) {
  if (element.type !== "cad_component" || !element.cad_component_id.startsWith("compact_mechanical_")) continue
  if (Object.values(element.position).some(n => n !== 0) || Object.values(element.rotation).some(n => n !== 0))
    throw Error("Mechanical model requires a component transform")
  const mesh = loadJscadPlan(element.model_jscad)
  if (!mesh.triangles.length) throw Error("Empty mechanical model")
  // The native loader returns Y-up GLTF coordinates. Report PCB X/Y/Z.
  const bounds = (["x", "z", "y"] as const).map(axis => [mesh.boundingBox.min[axis], mesh.boundingBox.max[axis]])
  meshes.push({ part: element.cad_component_id, bounds, triangles: mesh.triangles.length })
}
if (meshes.length !== 15) throw Error("Missing assembly bodies")
const base = meshes.find(r => r.part === "compact_mechanical_base_cad")
if (!base || Math.abs(base.bounds[0][0] + 17.5) > .002 || Math.abs(base.bounds[2][0] + 7.1) > .002)
  throw Error("Unexpected case bounds")
writeFileSync(folder + "viewer-check.json", JSON.stringify(meshes, null, 2) + "\n")
console.log(meshes.length, "verified CAD bodies")
