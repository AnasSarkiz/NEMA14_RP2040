import { expect, test } from "bun:test"
import { checkEachPcbTraceNonOverlapping } from "@nema14/compact-trace-checks"
import { checkEachPcbTraceNonOverlapping as historicalTraceCheck } from "@tscircuit/checks"
import type { AnyCircuitElement, PcbKeepout, PcbTrace } from "circuit-json"

const center = { x: 0, y: 0 }
const circle: PcbKeepout = {
  type: "pcb_keepout", pcb_keepout_id: "k", shape: "circle", center, radius: 3.2, layers: ["top"],
}
const square: PcbKeepout = {
  type: "pcb_keepout", pcb_keepout_id: "k", shape: "rect", center, width: 6.4, height: 6.4, layers: ["top"],
}

function check(
  keepout: PcbKeepout, points: [number, number][], layer: "top" | "bottom" = "top",
  traceCheck = checkEachPcbTraceNonOverlapping,
) {
  const trace: PcbTrace = {
    type: "pcb_trace", pcb_trace_id: "t",
    route: points.map(([x, y]) => ({ route_type: "wire", x, y, width: 0.30, layer })),
  }
  const circuit: AnyCircuitElement[] = [keepout, trace]
  return traceCheck(circuit, { minClearance: 0.15 })
}

test("a trace clears the circle even inside its bounding rectangle", () => {
  const corner: [number, number][] = [[1.5, 3.55], [2.5, 3.10]]
  expect(check(circle, corner)).toHaveLength(0)
  expect(check(circle, corner, "top", historicalTraceCheck)[0]?.type).toBe("pcb_trace_error")
  expect(check(square, corner)[0]?.type).toBe("pcb_trace_error")
})

test("circle clearance includes trace width, endpoints and the full rule margin", () => {
  expect(check(circle, [[-2, 3.51], [2, 3.51]])).toHaveLength(0)
  expect(check(circle, [[-2, 3.49], [2, 3.49]])[0]?.type).toBe("pcb_trace_error")
  expect(check(circle, [[3.49, 0], [4.5, 0]])[0]?.type).toBe("pcb_trace_error")
  expect(check(circle, [[-4, 0], [4, 0]])[0]?.type).toBe("pcb_trace_error")
})

test("the original keepout layer and advisory settings still apply", () => {
  const crossing: [number, number][] = [[-4, 0], [4, 0]]
  expect(check(circle, crossing, "bottom")).toHaveLength(0)
  expect(check({ ...circle, warning_only: true }, crossing)[0]?.type).toBe("pcb_keepout_overlap_warning")
})
