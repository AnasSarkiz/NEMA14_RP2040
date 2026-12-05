# NEMA14 JST motor assembly and routed copper

![Motor assembly, shaft face and native routed copper](motor-routing.png)

[Board, motor and harness GLB](nema14-jst-board-motor.glb) · [Exterior assembly GLB](motor-assembly.glb) · [Full native PCB and assembly](assembly.circuit.json) · [PCB circuit JSON](board.circuit.json) · [Parametric motor](motor.scad)

The full GLB comes from `assembly.circuit.json` through the project’s `circuit-json-to-gltf` exporter, with 1024-pixel board textures. It includes all 112 named scene nodes. Hide `CASE_LID` and `CASE_BASE` in a viewer with node visibility controls to inspect the PCB. The display file uses mesh compression with vertex quantization disabled with gltfpack 0.23.0 (`-kn -km -noq -cc`).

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

The independent copper check connects every assigned pad on 40 of 70 named nets. 30 nets still contain separate copper islands. The native board contains 293 trace records and 142 through vias, with a clipped GND reference on inner1. Each via uses a 0.60 mm land and a 0.30 mm drill. [Copper continuity and every open pad group](copper-audit.json)

U_PD.GND now reaches the inner1 GND plane through a 0.44 mm top trace and a 0.60/0.30 mm through via centered at (−13.46, 7.22) mm. The independent GND count falls from 12 copper islands to 11.

The two new 0.30 mm 3.3 V traces reduce that rail from 31 to 29 connected groups. The top trace joins C_IO10 to the MCU IOVDD22 land. The bottom trace joins two existing through vias. All 336 assigned electrical terminals have copper lands.

The enable branch joins U_MCU.GPIO8 to R_ENABLE.pin2 across top, inner2 and bottom copper using two 0.60/0.30 mm through vias. U_DRV.ENABLE_N still requires a connection. The independent audit reports two enable islands.

Trace records by layer are 182 top, 7 inner1, 40 inner2 and 64 bottom. The independent check measures intersections of copper polygons, plated barrels and pads. The thirteen pinned native clearance checks also pass. [Native checks](check-copper.ts)

The 31.4 mm board passes 25 of 59 electrical placement-distance targets. The assembly check moved the crystal clear of the USB center web. Both driver sense resistors pass the 4 mm pad-distance target. Their proposed wide return paths to the driver exposed pad still measure 5.386 and 6.083 mm against the 5 mm target. The critical routing gate also requires the two wide ground returns, Kelvin pickups and a continuous USB reference. Fabricator stackup, impedance and CAM checks remain open. [Placement distances](locality.json) · [Critical routing results](critical-routing.json)

A 0.60 mm ground return can reach a via beside the A4988 exposed pad only within a small pocket between driver pins. At 0.15 mm foreign-copper clearance, the best via center is 0.226 mm from the nearest solder land. With a 0.30 mm drill, a 0.60 mm via land overlaps a solder land by at least 0.074 mm. Shrinking the via land to 0.45 mm leaves only 0.001 mm nominal separation. This calculation excludes neighboring components and board traces, so their placement cannot improve the bound. A filled, copper-capped exposed-pad via requires fabricator and assembler approval for the selected stackup and paste pattern. [Measured via window](return-via-window.json) · [Reproduce the measurement](measure-return-via.py) · [Exposed-pad process options](../../experiments/ep-process/fab-review-notes.md)

## Motor and harness

The StepperOnline 14HM11-0404S-C14 custom drawing dated 26 November 2026 supplies the **35.2 mm maximum square**, **28.2 mm maximum body length**, Ø22 × 2 mm pilot, Ø5 × 24 mm shaft, 15 mm D-flat with 4.5 mm remaining thickness, and 26 ±0.2 mm pitch. The four M3 threads have 4 mm minimum depth on the **shaft face**. The CAD uses 2.5 mm blind pilot bores as thread symbols. The frame is a maximum-envelope solid. Cap details and chamfers are omitted. The 35.0 mm controller case and PCB mounting scheme remain as drawn.

The native assembly includes the motor frame, shaft and four color-coded leads in pin order, black A+, green A−, red B+, blue B−. The existing receiver stays with the four screws. An explicit **1.0 mm gap** between the receiver and rear motor face represents the unverified attachment. The model does not contain rear motor threads. Lead exit side and location are illustrative. The vendor specifies 300 ±10 mm leads; only the local routing is modeled. Harness slack and a retaining method require a physical installation.

The fastened enclosure check tests the case, installed screws, seated plugs and moving service tool against the motor. The continuous USB checks include the motor and installed lead envelopes. The nominal leads also clear the case, fasteners and receiver. Verify the actual rear interface, shaft alignment, cable retention and physical seating before selecting hardware. [Solid intersections](solid-checks.json) · [Motion results](reach-checks.json)

## Manufacturing plot readback

The compact Gerber and Excellon plots reproduce 40 connected nets and 30 open nets across 336 assigned terminals. There are zero shorts or sub-0.15 mm gaps between copper regions identified by different assigned nets. The plots contain 150 distinct plated drills and slots and six non-plated holes at the expected coordinates and dimensions. Each of the 142 tented via drills is covered on both sides. The seven bottom test points are paste-free. Thirty-eight copper regions have no assigned terminal, so their net identity needs review. [CAM report](cam-readback.json)

The top stencil omits 48 populated lands. The missing apertures are the 28 perimeter leads of U_DRV, eight leads each on U_IA and U_IB, and four lands on D_STATUS. The four lands on the DNP top encoder capacitors do receive paste. The installed Core build emits copper pads for the affected pill shapes without accompanying solder-paste records. All 319 declared apertures are present in the plots. Assembly release requires perimeter apertures for these fitted parts, a stencil decision for the no-stuff capacitors, and a separate exposed-pad and fabrication-process review.

Run `python3 mechanical/compact/check-cam-export.py /tmp/nema14-cam-review` from the study root with Bun dependencies, Shapely and the pinned Gerbonara reader installed. A new output directory receives the actual review plots and measured report. The command returns a failing release result while opens or fitted stencil omissions remain.

The independent USB placement and routing trial moves three components and improves the locality score from 25 to 29 of 59 while both panel connectors remain fixed. [USB routing trial and reproduction](../../experiments/compact-usb-escape/README.md)
