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

The four-layer native PCB and the independently read Gerber plots connect 50 of 70 named nets across all 336 assigned terminals. There are 20 open nets and 39 outstanding island joins. The board contains 404 trace records and 175 through vias. The native copper and plotted terminal-region checks report zero different-net shorts and zero clearance violations at 0.15 mm. [Copper connectivity](copper-audit.json) · [Gerber and drill readback](cam-readback.json)

Two MCU bypass capacitors now sit on the underside. C_DV50 is at (3.2725, 3.2271) mm. Its supply pad is 0.280 mm in Manhattan distance from DVDD50. The shortest measured supply path runs approximately 0.325 mm along track centerlines through one barrel, down from 20.096 mm through three barrels. Its new 0.250 mm ground branch connects the previously isolated ground land. C_IO33 is at (−3.7024, −0.9974) mm. Its supply land now joins the main 3.3 V island. Its pad distance to IOVDD33 is 3.430 mm, and the traced supply path is approximately 6.378 mm through two barrels. Both new supply and ground branches use 0.30 mm copper. These centerline sums exclude travel inside lands and along barrels. Rail impedance and bypass effectiveness require stack and return-path verification. The prior 0.407 mm ground stub had no assigned terminal after the capacitor moved. Removing it cleared one KiCad dangling-track finding.

The blue collector now joins its resistor on STATUS_B_C. Q_STATUS_B sits on the underside at (−10.60, 6.286) mm, rotated 180°. Its closest fitted neighbor is R_PD_CFG at 0.824 mm. Two 0.60/0.30 mm through vias carry the 0.16 mm collector trace across inner1. Both the transistor emitter and C_IADC_B.pin2 retain their connections to the main ground island. The ground fill remains one polygon after losing 1.149 mm², with no loss of projected ground under the screened top or inner2 USB, crystal, QSPI, switching or sense copper. The blue transistor gate now shares copper with the pull-down resistor through a 1.437 mm bottom trace. R_STATUS_PD_B is on the underside at (−11.0097, 4.4659) mm, rotated 90°. A separate 3.853 mm bottom trace grounds the resistor. The nearest fitted part is Q_STATUS_B, 0.810 mm away. The branch uses no additional vias. The other LED_B island is U_MCU.GPIO3.

Both power USB lands, the input bulk capacitor, TVS, divider input, motor bypass and both A4988 VBB pins share one copper island. The two new 0.45 mm supply branches measure 26.299 and 13.452 mm along the track centerlines. Each uses a 0.60 mm land and 0.30 mm drill through via. The motor current capacity and temperature rise still require the chosen stack and load.

The same input island now includes C_VCP.pin2 and R_PD.pin1. The two new 0.45 mm branches measure 7.939 and 17.308 mm. They add six tented 0.60/0.30 mm through vias. Only U_PD.VBUS and D_PD.anode remain isolated on PD_VBUS. The 0 Ω link R_PD retains its original PD_VHV connection; the affected 0.16 mm VHV track measures 71.510 mm, up from 70.574 mm. The controller supply routing and driver charge-pump behavior still need electrical review.

The new antipads and two short inner1 supply sections remove 10.511 mm² of ground relative to `2615d75`. The fill remains one polygon after an electrically isolated 0.01335 mm² fragment was removed. Its nearest ground land was 1.107 mm away. A top flash-select segment shortened from 4.335 to 4.221 mm to leave 0.504 mm between the trace and the new resistor via's ground void. The nearest screened critical inner2 trace is 6.339 mm from the new voids. No area of the measured top or inner2 USB, crystal, QSPI, switching or sense traces lost ground coverage from this change. Existing USB reference gaps and stack impedance remain open.

The A− winding crosses 4.672 mm on inner1 between existing barrels at the original 0.45 mm width. The 3.3 V bias feed uses 1.451 mm of top and 1.763 mm of inner1 copper at 0.30 mm width and adds one through via. Relative to `65f5092`, the three new via antipads and two inner1 tracks remove 5.931 mm² of ground. The fill remains one polygon. The added void stays at least 0.788 mm from the measured top-layer USB, clock, QSPI, switch-node and sense traces and removes zero area beneath those traces. USB reference continuity across the entire board still fails.

The two power-receptacle contacts J_PD.VBUS1 and J_PD.VBUS2 now share 0.45 mm top copper. Their two branches measure 6.636 mm and 1.228 mm. Two other new connections join three 3.3 V islands, and one joins two ground islands. The earlier crystal and USB contact change recovered four joins in commit `65f5092`.

The underside crystal is at (−5.48, 7.68) mm. Its input pad is 3.605 mm from the MCU input by the placement check. C_XIN and C_XOUT are 2.310 and 2.320 mm from their respective crystal pads. The output-series resistor remains 4.677 mm from the crystal against a 3 mm target. The new local input and output traces from the original clock vias measure 3.046 and 2.880 mm. The final C_XOUT position (−8.560, 7.770) mm clears the USB shell anchor. Clock startup and loading still need hardware validation.

The green LED control crosses 5.175 mm of inner1. Its track and three off-pad vias remove 3.454 mm² of ground in the routing comparison. The inner1 ground polygon remains connected. The nearest previously routed top-layer clock, QSPI, USB, switch-node or sense trace is 2.031 mm from the removed ground. Return-current performance and USB impedance still require the selected stack and validation.

R_VM_L now sits on top at (−1.6, −14.0) mm, 0.685 mm from the fitted body of C_VM_SENSE. Its 0.880 mm sense branch and 0.287 mm ground branch are both 0.16 mm wide. The plotted divider output connects R_VM_H.pin2, R_VM_L.pin1 and C_VM_SENSE.pin1. The RP2040 GPIO28 ADC input now joins these three terminals. The native and plotted copper preserve all 63 measured terminal groups from 23c5417, covering 288 of the 336 assigned terminals.

The ADC connection adds 31.053 mm of 0.16 mm copper across top, inner2 and bottom. Two tented through vias have 0.60 mm lands and 0.30 mm drills. Minimum measured foreign-copper clearance is 0.160 mm on the new traces and 0.151 mm at the via lands against the 0.15 mm rule. Local detours preserve DATA_CC2, QSPI_SD1 and both 0.30 mm supply branches. ADC noise and accuracy under motor load still require measurement.

Removing the old divider leads and unused buzzer and supply traces reduced the corrected KiCad dangling-track warnings from five to one. Two removed ground vias touched only the inner1 ground plane. Four dangling-via warnings remain. The divider-only revision reported 55 unconnected items, and both drill files match the updated PCB.

C_REF now sits on the bottom at (9.6, −6.8) mm. Its reference pad is 3.378 mm in plan from U_DRV.REF, versus 10.391 mm previously. A 2.164 mm trace joins C_REF to the VREF divider. A 3.199 mm trace joins its ground terminal to the local ground network. The driver REF pin is still isolated. One through via was removed. Three other trial branches approached the screw-head keepout and were discarded.

Both A4988 sense pins now reach their individual current-limit resistors. R_SA and R_SB sit at (1.90, −10.70) and (1.90, −12.30) mm. The 0.45 mm top traces measure 1.193 and 1.060 mm, respectively. Their nearest foreign copper is 0.1524 and 0.1653 mm away. Native copper and independent Gerber readback confirm both connections.

C_VM moved to the underside at (4.50, −10.90) mm. Its supply pad is 1.501 and 1.546 mm from VBB1 and VBB2 by the project's Manhattan-distance test. VBB1 now reaches C_VM.pin1 through 0.765 mm of top copper, one off-pad via and 1.975 mm of bottom copper. Both traces are 0.55 mm wide. The via is at (4.508, −8.971) mm with a 0.60 mm land and 0.30 mm drill. The closest foreign copper is 0.184 mm from the top trace, 0.176 mm from the bottom trace and 0.15145 mm from the via land. VBB2 now reaches the same capacitor through 2.205 mm of top copper, its own off-pad 0.60/0.30 mm via at (1.988, −13.774) mm, and a 5.423 mm inner2 trace to the VBB1 via. Both new traces are 0.55 mm wide. They clear foreign copper by 0.171 and 0.196 mm respectively. Independent Gerber readback confirms the three terminals form one island. On the current board, removing the VBB2 via in a test copy separates three groups. VBB2 stays with C_VCP.pin2, R_PD.pin1 stands alone, and the input stays with VBB1 and C_VM.pin1. Removing the common VBB1 via instead isolates VBB1 and C_VM.pin1 individually. VBB2 stays connected to the input. Each test preserves every terminal group on the other 69 nets. The intact board connects both VBB pins to the input. Its high-current return and thermal performance still need verification.

C_VREG now sits on the underside at (8.37, −12.09) mm. The pad-distance check from the capacitor to U_DRV.VREG improved from 8.934 to 0.346 mm against a 4 mm limit. Its 0.899 mm supply trace uses the retained regulator via. Its 2.535 mm ground trace joins the local capacitor return. Moving the 0.45 mm B− winding route and the 3.3 V via freed the VBB2 escape. Both previous terminal groups remain connected. The updated refill reports two dangling-track warnings and four dangling-via warnings.

R_BUZZER_GATE moved to (−0.625, −12.000) mm on the underside. A 1.440 mm trace preserves its gate and pull-down connection while freeing the bypass corridor. The drive side of this resistor remains open to RP2040 GPIO16. A 3.143 mm top ground path retains the encoder bulk and MCU bypass capacitor ground connections. The two dedicated shunt returns still pass their individual via-removal tests.

Each current-limit resistor now has its own 0.60 mm top trace and 0.60 mm land / 0.30 mm drill via to the inner1 ground plane. The A trace measures 0.656 mm to its via at (1.800, −11.450) mm. The B trace measures 0.668 mm to (1.047, −13.200) mm. Each barrel contacts only its own top trace and the inner1 pour. Removing the A via in a disposable board copy isolates only R_SA.pin2. Removing the B via isolates only R_SB.pin2. The detoured motor-voltage trace clears the A annulus by 0.188 mm. A continuous 0.60 mm return to the driver exposed pad, coupled noise and thermal performance remain unverified.

Seven 0.30 mm traces and three tented through vias join five previously separate groups on the supply rails. The 3.3 V island now includes the clock pull-up R_TEMP_SCL.pin2, the buzzer bypass C_BUZZER.pin1 and the optional encoder bulk capacitor land C_ENCODER_BULK.pin1. On ground, C_ENCODER_BULK.pin2 and C_IO33.pin2 join the main return. The 1.1 V rail now joins the DVDD50 pin group to C_VREG_OUT.pin1. The MCU regulator output and DVDD23 pins still need connections. The previous commit measured 56 outstanding joins after these connections.

The 0.30 mm driver logic supply branch now runs 3.768 mm on the bottom between existing vias. Its previous 5.899 mm top trace crossed the motor sense escape area. Native copper and independently read Gerbers both retain all 61 previously connected terminal groups, covering 265 assigned terminals. Removing this branch in a test split a 35-terminal supply island into groups of 32 and three. The three isolated pins were C_DRV_LOGIC.pin1, R_REF_H.pin1 and U_DRV.VDD. Both checks rejected that test board. The current [reference terminal groups](connected-terminal-groups.json) come from commit `2615d75`. The existing endpoint check also covers all 336 assigned pins.

C_IO1 now connects its 3.3 V and ground lands through two 0.30 mm underside branches. The supply pad is 3.032 mm straight-line and 3.425 mm Manhattan distance from RP2040 IOVDD1. The crystal case ground still reaches the ADC capacitor ground after the move. All previously connected terminal groups remain connected.

The 0.30 mm buzzer sink branch now connects the transistor, buzzer and flyback diode. Q_BUZZER and its gate pull-down share the underside near the buzzer. The pull-down attaches to the bottom gate junction locally, retiring a 19.342 mm bottom detour, an 11.758 mm inner2 segment and two through vias. The USB shell and PD configuration resistor retain their shared ground. The MCU PWM drive is still open.

The buck output now feeds U_DRV.VDD, C_DRV_LOGIC and the reference divider through a 10.835 mm, 0.16 mm inner2 logic-supply branch. R_PD_CFG now sits below its controller at (−10.92, 8.12) mm. The bottom configuration trace shortened from 27.300 to 0.909 mm. Its other land joins the main ground island. The winding supply has two remaining open terminals.

C_ADC now sits on the bottom at (4.76, −0.84) mm. Both capacitor lands connect to the main ground and MCU ADC supply islands. Its supply land is 2.036 mm from ADC_AVDD in plan and meets the 3.5 mm Manhattan placement target at 2.735 mm. The bypass loop inductance has not been qualified.

The power-good pull-up R_PG now reaches the main 3.3 V island through two 0.30 mm traces and a tented 0.60/0.30 mm through via at (−11.40, −13.72) mm. This location sits over the short base screw in plan. The modeled 4.50 mm head top is 1.80 mm below the 6.30 mm PCB underside. Verify the as-built screw seating and standoff on the fit fixture.

The red and blue LED cathode nets and the red collector net connect end to end. Moving the red transistor beside its resistor allowed the old gate stub and its via to be removed. The driver logic bypass now joins the same supply island as U_DRV.VDD and the main ground island. The temperature data pull-up joins the encoder SDA pin and a 3.3 V island. GPIO3 still needs copper to the blue control input. Additional I²C and supply branches also remain open.

Both USB data nets now connect the two reversible receptacle contacts, the protector lands and the connector-side series resistor lands. The RP2040 sides of both series resistors still need routing. RUN now connects all its assigned pads. The protector and both series resistors are on the bottom. The four USB pad-distance targets pass at 3.484 and 3.534 mm from receptacle to protection and 2.108 and 1.147 mm from MCU to series resistors. Overall, 35 of 59 locality targets pass. [Placement measurements](locality.json)

Only 12 of 23 screened top USB segments have a full-width reference beneath them. The 11 inner2 and 13 bottom segments lack a verified reference. The USB pair needs rerouting and a verified impedance stack. Wide driver returns and complete Kelvin pickup branches also remain open. [Critical paths](critical-routing.json)

The rebuilt assembly passes six interference and registration checks, 37 connector-motion sweeps and all 13 native copper checks. Native placement reports the two intended 0.72 mm USB mating-edge overhangs. The 96 fitted bodies have zero modeled volumetric overlaps. [Enclosure results](solid-checks.json) · [Motion results](reach-checks.json)

At the authored 0.15 mm clearance, the widest single top-layer trace that can escape the package’s foreign lands from the exposed pad is approximately 0.421 mm. The 0.60 mm return therefore needs a layer transition, even if surrounding parts move. [Footprint calculation](return-via-window.json)

A 0.60 mm ground return can reach a via beside the A4988 exposed pad only within a small pocket between driver pins. At 0.15 mm foreign-copper clearance, the best via center is 0.226 mm from the nearest solder land. With a 0.30 mm drill, a 0.60 mm via land overlaps a solder land by at least 0.074 mm. Shrinking the via land to 0.45 mm leaves only 0.001 mm nominal separation. This calculation excludes neighboring components and board traces, so their placement cannot improve the bound. A filled, copper-capped exposed-pad via requires fabricator and assembler approval for the selected stackup and paste pattern. [Measured via window](return-via-window.json) · [Reproduce the measurement](measure-return-via.py) · [Exposed-pad process options](../../experiments/ep-process/fab-review-notes.md)

## Motor and harness

The StepperOnline 14HM11-0404S-C14 custom drawing dated 26 November 2026 supplies the **35.2 mm maximum square**, **28.2 mm maximum body length**, Ø22 × 2 mm pilot, Ø5 × 24 mm shaft, 15 mm D-flat with 4.5 mm remaining thickness, and 26 ±0.2 mm pitch. The four M3 threads have 4 mm minimum depth on the **shaft face**. The CAD uses 2.5 mm blind pilot bores as thread symbols. The frame is a maximum-envelope solid. Cap details and chamfers are omitted. The 35.0 mm controller case and PCB mounting scheme remain as drawn.

The native assembly includes the motor frame, shaft and four color-coded leads in pin order, black A+, green A−, red B+, blue B−. The existing receiver stays with the four screws. An explicit **1.0 mm gap** between the receiver and rear motor face represents the unverified attachment. The model does not contain rear motor threads. Lead exit side and location are illustrative. The vendor specifies 300 ±10 mm leads; only the local routing is modeled. Harness slack and a retaining method require a physical installation.

The fastened enclosure check tests the case, installed screws, seated plugs and moving service tool against the motor. The continuous USB checks include the motor and installed lead envelopes. The nominal leads also clear the case, fasteners and receiver. Verify the actual rear interface, shaft alignment, cable retention and physical seating before selecting hardware. [Solid intersections](solid-checks.json) · [Motion results](reach-checks.json)

## Manufacturing plot readback

The compact Gerber and Excellon plots reproduce 50 connected nets and 20 open nets across 336 assigned terminals. There are zero shorts or sub-0.15 mm gaps between copper regions identified by different assigned nets. The plots contain 183 distinct plated drills and slots and six non-plated holes at the expected coordinates and dimensions. Each of the 175 tented via drills is covered on both sides. The seven bottom test points are paste-free. Thirty-eight copper regions have no assigned terminal, so their net identity needs review. [CAM report](cam-readback.json)

The corrected development stencil has 274 top and 89 bottom apertures. The production plots now cover all 28 A4988 perimeter leads, all eight leads on each INA240, and all four D_STATUS lands. They exclude the four DNP encoder capacitor lands. The additional openings follow the installed rounded copper lands at 1:1. The existing A4988 exposed-pad aperture is unchanged. Stencil foil thickness, exposed-pad coverage, paste transfer and the assembler's process still require review.

Run `python3 mechanical/compact/check-cam-export.py /tmp/nema14-cam-review` from the study root with Bun dependencies, Shapely and the pinned Gerbonara reader installed. A new output directory receives the actual review plots and measured report. The command returns a failing release result while opens or fitted stencil omissions remain.

The [earlier USB escape trial](../../experiments/compact-usb-escape/README.md) documents the first two connector-to-protector branches.
