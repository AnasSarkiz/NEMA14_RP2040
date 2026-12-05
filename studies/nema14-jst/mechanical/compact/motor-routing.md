# NEMA14 JST motor assembly and first routed copper

![Motor assembly, shaft face and native routed copper](motor-routing.png)

[Exterior assembly GLB](motor-assembly.glb) · [Full native PCB and assembly](assembly.circuit.json) · [PCB circuit JSON](board.circuit.json) · [Parametric motor](motor.scad)

## Copper on the 31.4 mm board

| Net or branch | From | To | Layer | Width | Native length |
|---|---|---|---|---:|---:|
| PD_CC2 | J_PD.CC2 | U_PD.CC2 | Top | 0.20 mm | 5.590 mm |
| I_B_RAW | U_IB.OUT | R_IB.pin1 | Top | 0.20 mm | 13.858 mm |
| KELVIN_A_POS | R_SHUNT_A.pin1 | U_IA.IN_POS | Top | 0.16 mm | 3.211 mm |

The two named two-terminal nets have copper from pad to pad. KELVIN_A_POS connects one input of the differential current-sense channel. Its return and the high-current branch at the shunt remain open, so Kelvin performance is unverified. The board has 70 named nets, 336 logical pin assignments, five physical traces including the two earlier V3V3 segments, and zero vias. Complete motor power paths, the other sense pickups, PD_CC1, USB data routing and returns still need work. A PD_CC1 candidate intersected a screw keepout. The first top-side phase-A negative sense candidate required a wide detour around other copper and was left out.

The TSX entrypoint owns the three new paths. The existing build checks trace, pad, hole, keepout, edge and cutout clearance against the full compact board. The compact verification also checks both endpoints of each added path and its native width and layer. Two existing 0.72 mm USB courtyard overhangs remain. [Native placement report](placement.json) · [Build checks](check.py)

## Motor and harness

The StepperOnline 14HM11-0404S-C14 custom drawing dated 26 November 2026 supplies the **35.2 mm maximum square**, **28.2 mm maximum body length**, Ø22 × 2 mm pilot, Ø5 × 24 mm shaft, 15 mm D-flat with 4.5 mm remaining thickness, and 26 ±0.2 mm pitch. The four M3 threads have 4 mm minimum depth on the **shaft face**. The CAD uses 2.5 mm blind pilot bores as thread symbols. The frame is a maximum-envelope solid. Cap details and chamfers are omitted. The 35.0 mm controller case and PCB mounting scheme remain as drawn.

The native assembly includes the motor frame, shaft and four color-coded leads in pin order, black A+, green A−, red B+, blue B−. The existing receiver stays with the four screws. An explicit **1.0 mm gap** between the receiver and rear motor face represents the unverified attachment. The model does not contain rear motor threads. Lead exit side and location are illustrative. The vendor specifies 300 ±10 mm leads; only the local routing is modeled. Harness slack and a retaining method require a physical installation.

The fastened enclosure check tests the case, installed screws, seated plugs and moving service tool against the motor. The continuous USB checks include the motor and installed lead envelopes. The nominal leads also clear the case, fasteners and receiver. Verify the actual rear interface, shaft alignment, cable retention and physical seating before selecting hardware. [Solid intersections](solid-checks.json) · [Motion results](reach-checks.json)
