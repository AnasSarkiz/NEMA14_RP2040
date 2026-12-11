# NEMA14 JST regulator capacitor routing trial

The trial supplies the 1 µF regulator output capacitor and preserves the motor, USB and sense terminal connections from the [retained board](../mcu-output-routing/). The regulator input capacitor now has a 23.660 mm routed positive path to its MCU pin. The control measures 2.351 mm. The control remains the working layout.

| Independent check | Control | Trial |
| --- | ---: | ---: |
| Complete nets, native and plotted | 54 of 70 | 54 of 70 |
| Refilled KiCad unconnected items | 36 | 34 |
| 1.1 V terminal islands | 3 | 2 |
| 3.3 V terminal islands | 16 | 15 |
| Native shorts / clearance violations | 0 / 0 | 0 / 0 |
| Gerber shorted groups / named copper clearance errors | 0 / 0 | 0 / 0 |
| Previously joined native / plotted terminal groups lost | 0 / 0 | 0 / 0 |
| Plated vias with 0.30 mm holes and at least 0.45 mm lands | 212 | 213 |
| Top / bottom stencil apertures | 355 / 0 | 355 / 0 |

KiCad reports 116 footprint-library notices on both boards. The 59 placement-locality checks pass. The trial has 16 routed USB segments with full-width ground underneath in the drilled copper plots. The USB pair still has opens, and its impedance and stack remain unqualified. Motor current paths, shunt returns and the second RP2040 core-supply island also remain open.

## Changes that produced these measurements

The two identical Samsung CL05A105KA5NQNC capacitors (C52923) exchanged positions on top. The output capacitor connects directly to VREG_OUT with 1.615 mm of new 0.25 mm top copper. Including the pad-centre connections, the positive path measures 2.285 mm. A 1.693 mm, 0.20 mm top trace restores USB D− between the MCU and its series resistor. The voltage monitor uses 1.609 mm of 0.16 mm top copper to its original barrel.

The previous input-capacitor feed occupied the clearance envelope of the new output land. Its obsolete branch was removed. The three MCU power pins initially formed an isolated 3.3 V island. The DATA_PRESENT via moved from (6.825, 1.435) to (6.775, 1.385) mm. It keeps its 0.60 mm land and 0.30 mm drill. Both original signal traces follow it. This opened a site for a 0.45/0.30 mm 3.3 V via at (7.052742, 2.027234) mm. The 0.25 mm top and inner2 feed to the existing trunk is 14.422 mm. The independently read ground foil retains every previously verified connection between the original 50 ground barrels at all six screened widths through 1.0 mm.

The 1 µF input capacitor reaches C_ADC through 3.953 mm of top copper. On the actual four-layer board it takes a much longer route back to VREG_IN. The lengths below follow centreline copper between pad centres including the planar junctions. They exclude barrel depth and do not measure loop inductance or transient performance.

| Routed positive path | Control | Trial |
| --- | ---: | ---: |
| VREG_OUT to its 1 µF capacitor | Open | 2.285 mm |
| VREG_IN to its 1 µF capacitor | 2.351 mm | 23.660 mm |
| ADC_AVDD to its bypass capacitor | 13.596 mm | 19.838 mm |
| MCU USB D− to the series resistor | 1.577 mm | 1.766 mm |

A local shortcut between the input capacitor's positive pad and the regulator launch yielded no legal candidate under the checked via, copper, mask and ground-reference rules. Keeping a short 3.3 V route across the front of GPIO28 instead disconnected the voltage monitor. For a placement-only remedy, 156,224 poses met the input-capacitor pad-distance limit on a 0.025 mm grid at four rotations. Of these, 6,282 could reach both a local top power region and a grounded top region. Every one conflicted with a fixed component courtyard. All 103 poses that also cleared foreign copper intersected the MCU courtyard. A new local arrangement must provide the capacitor with both a short connection to the MCU and a nearby ground return while preserving the monitor and the USB escape.

## Routing and assembly evidence

Capacity Autorouter 0.0.1169 ran with 16 critical and restoration requests around 411 fixed paths. It stopped at the phase-A shunt return after 3.86 seconds, with 588,164 KiB peak memory. It emitted no solved routes. The saved trial was reconstructed from the specific blocked geometry and verified separately. The source and router bundle contains the original request, pinned lockfile, exact invocation, status and replayable trial board.

The schematic comparison found all 106 WAGO references and the reviewed motor contacts and pin mappings. All 96 fitted parts remain on top. The underside has the DNP encoder and seven bare test pads. The multiset of all 96 placed CAD models and their transforms, all 366 SMT lands, holes and keepouts matches the control to 0.0000001 mm. This preserves the geometry used for the 37 closed-lid service sweeps and the 0.522 mm minimum fitted-body gap. The motor assembly still uses a conditional rear fixture. The motor drawing verifies its threaded positions on the shaft face.

[Top PCB SVG](top.svg) · [Bottom PCB SVG](bottom.svg) · [Motor assembly and PCB](motor-routing.png) · [Measurements](review.json) · [Board, positions and router replay](source-and-router.zip) · [KiCad, copper, drills, stencil and geometry checks](engineering-checks.zip)

To reproduce the board, extract positions.json and copper.json beside a copy of the [reviewed board builder](../guarded-winding-routing/build.ts) in a sibling directory under experiments and run the builder with Bun and the desired Circuit JSON output path. Two independent TSX builds produced SHA-256 `d10e0af4d8a4c0633903f737f40388f65c27f12dcce085d655fad02541407a09`. The engineering plots are development artifacts.
