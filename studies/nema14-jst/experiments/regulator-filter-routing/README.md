# NEMA14 JST regulator and phase-A filter routing

The RP2040 regulator output now reaches its 1 µF capacitor and the existing DVDD50 island. The input capacitor and voltage monitor remain connected. The DVDD23 island still needs a supply connection. This is a development checkpoint in draft PR #4. The [retained control](../mcu-output-routing/) and [earlier capacitor exchange](../regulator-capacitor-exchange/) remain reproducible.

| Measured on the rebuilt PCB | Retained control | Prior exchange | This checkpoint |
| --- | ---: | ---: | ---: |
| VREG_OUT to 1 µF positive land, mm | Open | 2.285 | 2.285 |
| VREG_IN to 1 µF positive land, mm | 2.351 | 23.660 | 2.837 |
| ADC_AVDD to bypass positive land, mm | 13.596 | 19.838 | 11.954 |
| GPIO28 to monitor divider, mm | 29.833 | 29.958 | 28.884 |
| Complete terminal nets | 54/70 | 54/70 | 54/70 |
| Refilled KiCad unconnected items | 36 | 34 | 35 |
| Native shorts / copper clearance violations | 0 / 0 | 0 / 0 | 0 / 0 |

All previously connected terminal groups on the retained control survive the native and drilled artwork checks. Relative to the earlier capacitor exchange, the C_IO42 positive land is open again. Its 0.541 mm² top escape region yielded no normal through-via site with the inspected copper fixed. The series-resistor D− branch grows from 1.577 to 1.766 mm relative to the retained control. Phase-A resistor to filter and filter to GPIO26 measure 1.415 and 9.023 mm, previously 1.264 and 8.720 mm. Path figures follow nominal copper in XY between pad centres and exclude barrel depth and loop inductance.

## Copper and verification

Capacity Autorouter 0.0.1169 received the two unresolved monitor and ground connections in the regulator area after the [coordinated critical-bank attempt](../regulator-capacitor-exchange/). The saved request contains 408 fixed paths. The solver stopped at the monitor escape in 4.47 seconds with 565,744 KiB peak resident memory. Its status and exact input are in [the router replay](router-replay.zip). After extraction, install its locked dependencies with `npm ci` and run `bun route.ts input.srj.json router 100 2`.

The repair shifts phase-A filter C_IADC_A from (6.250, −2.310) to (6.225, −2.310) mm and reconnects its two signal branches and ground. The monitor reaches its relocated through-via at (7.277311, −2.357522) mm. The nearest foreign top copper is the phase-A ADC trace at a nominal 0.15284 mm edge gap. The inner2 gap to that net is 0.15818 mm. The two 1 µF parts retain their exchanged positions. A 6.358 mm, 0.25 mm-wide inner2 feed joins the regulator and ADC supply barrels without adding a drill. The six inner1 web screens through 1.0 mm retain every previously connected ground-barrel pair.

The plotted top ground paths from the input and output capacitors to the same 0.30 mm drilled barrel measure 2.074 and 2.237 mm. A continuous 5.737 mm inner1 path connects that barrel to the MCU ground barrel. These are geometric path witnesses.

The four plotted copper layers and plated drills reconstruct the same 54 complete nets. All 213 vias have 0.30 mm holes, lands of at least 0.45 mm and complete nominal rings in all four copper files. The plots contain zero shorted net groups and zero named copper clearance errors. KiCad reports 116 footprint-library notices and 35 unconnected items. All 59 pad-locality checks pass. The WAGO comparison verifies all 106 references and the numbered contacts, including the motor mapping. The plated and unplated hole geometry matches the control.

All 96 fitted parts remain on top. The bottom contains the DNP encoder and seven bare test pads. The plotted stencil has 355 top apertures and zero bottom apertures. The supplier-model bounding boxes have a minimum nominal gap of 0.522 mm across 4,560 pairs. The native builder repeats its two overlap warnings for R_SHUNT_A/C_IADC_B and C_TEMP/D_PWR. The assembled model retains positive body clearance at both pairs. All 37 recalculated USB, JST and tool sweep intersections are empty in the closed assembly. The motor's four rear anchors remain a conditional fixture. The supplier drawing verifies shaft-face threads only.

## Open release checks

Both 0.60 mm driver shunt-return corridors fail. Several winding, supply and USB data branches are open. The 16 routed USB segments have full-width ground underneath in the plotted board. Finishing the pair and confirming 90 Ω differential impedance on the chosen fabrication stack remain necessary. The narrow monitor-via clearance, 0.075 mm minimum nominal annular ring, motor attachment, actual cable service motion, stencil and process tolerances also require qualification.

From the study directory, run `bun run compact:regulator-filter /tmp/nema14-jst.json`. Two independently built outputs, including the integrated PR command, matched SHA-256 `a1ebe0d5d3bfb96f8b93a17a42c95dbac61d69b302f10595dc0a7acf7e757400`. The engineering archive includes the Gerbers, drills, KiCad report, native copper check, critical-path results, enclosure motion, placement checks and measurements.

[Top PCB SVG](top.svg) · [Bottom PCB SVG](bottom.svg) · [PCB and motor assembly](motor-routing.png) · [Measurements](review.json) · [Manufacturing and mechanical checks](engineering-checks.zip)
