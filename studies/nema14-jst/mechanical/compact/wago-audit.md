# NEMA14 JST component, schematic and routing audit

[Seven-sheet schematic PDF](schematic.pdf) · [Motor assembly and copper](motor-routing.md) · [Frozen NEMA14 WAGO source](https://github.com/AnasSarkiz/NEMA14_RP2040_V2/tree/1bedc87e95d88da2487e9e01c44a7dc101105816)

The compact board carries all 106 WAGO component references and all 70 logical nets. The comparison uses the WAGO package entrypoint `index.circuit.json`, Git blob `260e45abd917e1b8f193845ebe09d6bf29c17904`. Every resistor, capacitor, inductor, IC and other retained component matches its manufacturer and supplier part and recorded electrical values. The three substitutions are J_MOTOR (250-204 to SM04B-SRSS-TB) and both USB-C receptacles (USB4145-03-0070-C to TYPE-C-31-M-12). The four motor contacts remain 1 black A+, 2 green A−, 3 red B+, 4 blue B−. The SH hold-downs are mechanical.

Each new USB receptacle combines two pairs of VBUS contacts and two pairs of ground contacts on shared solder lands. Expanding these lands into their mating-face contacts gives the same power, ground, CC, data and NC assignment on both designs. The physical PCB therefore has 336 connected pin assignments instead of 344. All four shell tabs on each USB are grounded in the netlist. U_ENCODER and its two top capacitors are DNP. The seven bottom probe pads are exposed copper. There are 96 fitted bodies. All 4,560 pairs of transformed supplier-body bounding boxes are separated. The closest pair is U_FLASH and U_IA at 0.535 mm. This clearance applies to nominal CAD geometry. [Repeatable part and pin comparison](check-wago.py)

The native board build calls the same functional-sheet preparation used by the [RP2040 reference](https://github.com/AnasSarkiz/NEMA14_RP2040/blob/7796b3693d37446b3e98d322dab3651b43ae8b95/scripts/prepare-schematic.ts), including the additional inline-current sheet from the frozen WAGO design. The generator reads this board’s live native symbols and pin metadata and emits seven A4 sheets. Every reference has one symbol. All 336 assigned pins reach their own named network through drawn conductors or net labels, and 36 unused electrical pins have explicit NC marks. The two JST hold-downs are omitted from the electrical symbol. The checks cover component-symbol overlaps, pin numbers, wire intersections, junctions and label continuity. Notes identify the actual USB and JST parts, current-sense channels, encoder population and development status. [Schematic verification](check-drawing.py)

## Copper and placement

The four-layer native PCB and the independently read Gerber plots connect 49 of 70 named nets across all 336 assigned terminals. There are 21 open nets and 53 outstanding island joins. The board contains 376 trace records and 160 through vias. The native copper and plotted terminal-region checks report zero different-net shorts and zero clearance violations at 0.15 mm. [Copper connectivity](copper-audit.json) · [Gerber and drill readback](cam-readback.json)

R_VM_L now sits on top at (−1.6, −14.0) mm, 0.685 mm from the fitted body of C_VM_SENSE. Its 0.880 mm sense branch and 0.287 mm ground branch are both 0.16 mm wide. The plotted divider output connects R_VM_H.pin2, R_VM_L.pin1 and C_VM_SENSE.pin1. The RP2040 GPIO28 ADC input now joins these three terminals. The native and plotted copper preserve all 61 measured terminal groups from fd76009, covering 274 of the 336 assigned terminals.

The ADC connection adds 31.053 mm of 0.16 mm copper across top, inner2 and bottom. Two tented through vias have 0.60 mm lands and 0.30 mm drills. Minimum measured foreign-copper clearance is 0.160 mm on the new traces and 0.151 mm at the via lands against the 0.15 mm rule. Local detours preserve DATA_CC2, QSPI_SD1 and both 0.30 mm supply branches. ADC noise and accuracy under motor load still require measurement.

Removing the old divider leads and unused buzzer and supply traces reduced the corrected KiCad dangling-track warnings from five to one. Two removed ground vias touched only the inner1 ground plane. Four dangling-via warnings remain. The divider-only revision reported 55 unconnected items, and both drill files match the updated PCB.

C_REF now sits on the bottom at (9.6, −6.8) mm. Its reference pad is 3.378 mm in plan from U_DRV.REF, versus 10.391 mm previously. A 2.164 mm trace joins C_REF to the VREF divider. A 3.199 mm trace joins its ground terminal to the local ground network. The driver REF pin is still isolated. One through via was removed. Three other trial branches approached the screw-head keepout and were discarded.

Both A4988 sense pins now reach their individual current-limit resistors. R_SA and R_SB sit at (1.90, −10.70) and (1.90, −12.30) mm. The 0.45 mm top traces measure 1.193 and 1.060 mm, respectively. Their nearest foreign copper is 0.1524 and 0.1653 mm away. Native copper and independent Gerber readback confirm both connections.

C_VM moved to the underside at (4.50, −10.90) mm. Its supply pad is 1.501 and 1.546 mm from VBB1 and VBB2 by the project's Manhattan-distance test. C_VM.pin1 still needs its motor-supply connection.

Each current-limit resistor now has its own 0.60 mm top trace and 0.60 mm land / 0.30 mm drill via to the inner1 ground plane. The A trace measures 0.656 mm to its via at (1.800, −11.450) mm. The B trace measures 0.668 mm to (1.047, −13.200) mm. Each barrel contacts only its own top trace and the inner1 pour. Removing the A via in a disposable board copy isolates only R_SA.pin2. Removing the B via isolates only R_SB.pin2. The detoured motor-voltage trace clears the A annulus by 0.188 mm. A continuous 0.60 mm return to the driver exposed pad, coupled noise and thermal performance remain unverified.

Seven 0.30 mm traces and three tented through vias join five previously separate groups on the supply rails. The 3.3 V island now includes the clock pull-up R_TEMP_SCL.pin2, the buzzer bypass C_BUZZER.pin1 and the optional encoder bulk capacitor land C_ENCODER_BULK.pin1. On ground, C_ENCODER_BULK.pin2 and C_IO33.pin2 join the main return. The 1.1 V rail now joins the DVDD50 pin group to C_VREG_OUT.pin1. The MCU regulator output and DVDD23 pins still need connections. The previous commit measured 56 outstanding joins after these connections.

The 0.30 mm driver logic supply branch now runs 3.768 mm on the bottom between existing vias. Its previous 5.899 mm top trace crossed the motor sense escape area. Native copper and independently read Gerbers both retain all 61 previously connected terminal groups, covering 265 assigned terminals. Removing this branch in a test split a 35-terminal supply island into groups of 32 and three. The three isolated pins were C_DRV_LOGIC.pin1, R_REF_H.pin1 and U_DRV.VDD. Both checks rejected that test board. The [reference terminal groups](connected-terminal-groups.json) come from commit 650622f. The existing endpoint check also covers all 336 assigned pins.

C_IO1 now connects its 3.3 V and ground lands through two 0.30 mm underside branches. The supply pad is 3.032 mm straight-line and 3.425 mm Manhattan distance from RP2040 IOVDD1. The crystal case ground still reaches the ADC capacitor ground after the move. All previously connected terminal groups remain connected.

The 0.30 mm buzzer sink branch now connects the transistor, buzzer and flyback diode. Q_BUZZER and its gate pull-down share the underside near the buzzer. The pull-down attaches to the bottom gate junction locally, retiring a 19.342 mm bottom detour, an 11.758 mm inner2 segment and two through vias. The USB shell and PD configuration resistor retain their shared ground. The MCU PWM drive is still open.

The buck output now feeds U_DRV.VDD, C_DRV_LOGIC and the reference divider through a 10.835 mm, 0.16 mm inner2 logic-supply branch. R_PD_CFG now sits below its controller at (−10.92, 8.12) mm. The bottom configuration trace shortened from 27.300 to 0.909 mm. Its other land joins the main ground island. The separate winding supply and current returns remain open.

C_ADC now sits on the bottom at (4.76, −0.84) mm. Both capacitor lands connect to the main ground and MCU ADC supply islands. Its supply land is 2.036 mm from ADC_AVDD in plan and meets the 3.5 mm Manhattan placement target at 2.735 mm. The bypass loop inductance has not been qualified.

The power-good pull-up R_PG now reaches the main 3.3 V island through two 0.30 mm traces and a tented 0.60/0.30 mm through via at (−11.40, −13.72) mm. This location sits over the short base screw in plan. The modeled 4.50 mm head top is 1.80 mm below the 6.30 mm PCB underside. Verify the as-built screw seating and standoff on the fit fixture.

The red and blue LED cathode nets and the red collector net connect end to end. Moving the red transistor beside its resistor allowed the old gate stub and its via to be removed. The driver logic bypass now joins the same supply island as U_DRV.VDD and the main ground island. The temperature data pull-up joins the encoder SDA pin and a 3.3 V island. The blue collector and additional I²C and supply branches remain open.

Both USB data nets now connect the two reversible receptacle contacts, the protector lands and the connector-side series resistor lands. The RP2040 sides of both series resistors still need routing. RUN now connects all its assigned pads. The protector and both series resistors are on the bottom. The four USB pad-distance targets pass at 3.484 and 3.534 mm from receptacle to protection and 2.108 and 1.147 mm from MCU to series resistors. Overall, 30 of 59 locality targets pass. [Placement measurements](locality.json)

Only 12 of 23 screened top USB segments have a full-width reference beneath them. The 11 inner2 and 13 bottom segments lack a verified reference. The USB pair needs rerouting and a verified impedance stack. Wide driver returns and complete Kelvin pickup branches also remain open. [Critical paths](critical-routing.json)

The rebuilt assembly passes six interference and registration checks, 37 connector-motion sweeps and all 13 native copper checks. Native placement reports the two intended 0.72 mm USB mating-edge overhangs. The 96 fitted bodies have zero modeled volumetric overlaps. [Enclosure results](solid-checks.json) · [Motion results](reach-checks.json)

From this study directory, run `npm run source:check`, `python3 mechanical/compact/check-wago.py` and `python3 mechanical/compact/check-drawing.py`. Run `python3 scripts/inspect-copper.py mechanical/compact/board.circuit.json /tmp/nema14-copper.json` for full connectivity and clearance. It exits nonzero while physical nets remain open. The geometry checks use the compact geometry requirements.


## Independent KiCad export checks

KiCad 10.0.8 checked the PCB and project emitted by circuit-json-to-kicad 0.0.230. It reported zero shorting items in both runs. The converter’s cached fill produced 77 unconnected items. Refilling the same zones produced 53. Each KiCad item counts an outstanding physical connection, so this count uses a different unit from the 21 open logical nets in the native check.

The refilled export still reports 37 copper-to-edge errors and three keepout errors. The source specifies 0.25 mm edge clearance. The emitted project omits that setting, and KiCad reports a 0.50 mm requirement. The keepout findings identify the power USB footprint and two non-plated holes. Silkscreen and dangling-via findings also require review. No rule overrides or DRC exclusions were applied. [Exported rules and finding counts](kicad-drc-summary.json)

From the study directory, run `python mechanical/compact/check-kicad-export.py /path/to/new-review-directory` with Bun, the locked project dependencies and KiCad CLI installed. This creates the review PCB, project, two full DRC reports and a summary. The command returns a failing status while findings remain.

### Exported edge and screw rules

KiCad reported 37 copper-to-edge violations at the pinned exporter's 0.50 mm default. Applying the source's 0.25 mm rule to identical board geometry cleared those findings. The remaining three keepout items were the J_PD footprint and the two mounting-hole pads. Changing only the pad and footprint permissions on the two screw rule areas cleared all three. Tracks, vias and copper pours stayed prohibited inside both areas. [Edge comparison](edge-rule-comparison.json) · [Placement-flag comparison](keepout-export-comparison.json)

The 0.0.284 diagnostic export reproduced these settings directly and reported 53 unconnected items, zero shorting items and zero error-severity violations after refill. Silkscreen, footprint-library and dangling-copper warnings remain. The same isolated control and direct re-export on commit `26c8bd0` retained its 75 unconnected items. Run the pinned check with `--compare-source-edge --compare-placement-flags` to reproduce the controls. The checks leave the original export and project dependencies intact.

The frozen WAGO MCU-side D− escape uses two vias with 0.45 mm lands and 0.30 mm drills. Its D+ branch stays on top. Transforming those routes into the compact MCU frame encounters fixed lands and existing copper with the current 0.60 mm via lands. A separate paired trial connected D+ and D− but split the flash SD3 and ground connections. Neither trial was adopted.

An independent polygonal readback of the frozen WAGO board found all 70 nets connected, zero copper shorts and zero gaps below 0.15 mm between different nets. Applying the compact drill-spacing screen to that reference flags two copper-plated to non-plated drill gaps of 0.332 mm and 0.364 mm against 0.45 mm. The compact board passes that same drill-spacing check. WAGO used 251 vias with 0.45 mm lands and 106 with 0.50 mm lands, all with 0.30 mm drills. The compact board uses 0.60 mm lands. To reproduce the reference check, run `scripts/inspect-copper.py` against the frozen `index.circuit.json` cited above.
