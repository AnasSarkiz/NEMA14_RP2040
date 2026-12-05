# NEMA14 JST motor assembly and routed copper

![Motor assembly, shaft face and native routed copper](motor-routing.png)

[Exterior assembly GLB](motor-assembly.glb) · [Full native PCB and assembly](assembly.circuit.json) · [PCB circuit JSON](board.circuit.json) · [Parametric motor](motor.scad)

## Copper on the 31.4 mm board

| Net or branch | From | To | Layer | Width | Native length |
|---|---|---|---|---:|---:|
| PD_CC1 | U_PD.CC1 | J_PD.CC1 | Top | 0.20 mm | 11.116 mm |
| PD_CC2 | J_PD.CC2 | U_PD.CC2 | Top | 0.20 mm | 5.313 mm |
| I_B_RAW | U_IB.OUT | R_IB.pin1 | Top | 0.20 mm | 13.858 mm |
| I_B_ADC | R_IB.pin2 | U_MCU.GPIO27 | Top | 0.20 mm | 8.378 mm |
| I_B_ADC | R_IB.pin2 | C_IADC_B.pin1 | Top | 0.20 mm | 10.778 mm |
| CP1 | U_DRV.CP1 | C_CP.pin1 | Top | 0.20 mm | 1.488 mm |
| CP2 | U_DRV.CP2 | C_CP.pin2 | Top | 0.20 mm | 1.486 mm |
| BUCK_BST | U_BUCK.BST | C_BOOTSTRAP.pin1 | Top | 0.20 mm | 1.406 mm |
| KELVIN_A_POS | R_SHUNT_A.pin1 | U_IA.IN_POS | Top | 0.16 mm | 3.211 mm |

Seven of the 70 named nets have verified copper between all their assigned pads. The three-terminal I_B_ADC net joins the 100 Ω filter resistor to GPIO27 and the 10 nF capacitor. The capacitor branch is 10.778 mm long. Filter grounding, noise and ADC settling still need review. KELVIN_A_POS ends on the amplifier input. Phase A still needs its negative pickup and winding power path. The board has 336 logical pin assignments, eleven physical traces including two local V3V3 segments, and zero vias.

The straight CC1 escape crossed CC2 near (−10.648, 8.743) mm. A 0.10 mm top-layer search compared route orders around the full pad field and all four screw reserves. Starting with CC1 left no CC2 path in that search. Keeping the previous CC2 allowed an 11.116 mm CC1. The selected pair keeps that inward CC1 escape and shortens CC2 from 5.590 to 5.313 mm. The emitted CC lines have 0.628 mm minimum edge-to-edge clearance and at least 0.942 mm to the 6.4 mm square screw reserves. Every new route begins and ends on physical top pad copper.

A 0.45 mm top-layer search found no clear direct winding return for A_MINUS or B_MINUS, or regulation path for SENSE1 or SENSE2. Each phase-B differential pickup could escape alone. Neither order yielded both within 1.5 times their direct lengths in the local search. These paths, USB data, ground returns and motor power remain open. The source build checks trace, pad, hole, screw reserve, outline and cutout clearance. Two 0.72 mm USB courtyard overhangs remain. [Native placement report](placement.json) · [Endpoint and connectivity checks](check.py)

## Motor and harness

The StepperOnline 14HM11-0404S-C14 custom drawing dated 26 November 2026 supplies the **35.2 mm maximum square**, **28.2 mm maximum body length**, Ø22 × 2 mm pilot, Ø5 × 24 mm shaft, 15 mm D-flat with 4.5 mm remaining thickness, and 26 ±0.2 mm pitch. The four M3 threads have 4 mm minimum depth on the **shaft face**. The CAD uses 2.5 mm blind pilot bores as thread symbols. The frame is a maximum-envelope solid. Cap details and chamfers are omitted. The 35.0 mm controller case and PCB mounting scheme remain as drawn.

The native assembly includes the motor frame, shaft and four color-coded leads in pin order, black A+, green A−, red B+, blue B−. The existing receiver stays with the four screws. An explicit **1.0 mm gap** between the receiver and rear motor face represents the unverified attachment. The model does not contain rear motor threads. Lead exit side and location are illustrative. The vendor specifies 300 ±10 mm leads; only the local routing is modeled. Harness slack and a retaining method require a physical installation.

The fastened enclosure check tests the case, installed screws, seated plugs and moving service tool against the motor. The continuous USB checks include the motor and installed lead envelopes. The nominal leads also clear the case, fasteners and receiver. Verify the actual rear interface, shaft alignment, cable retention and physical seating before selecting hardware. [Solid intersections](solid-checks.json) · [Motion results](reach-checks.json)
