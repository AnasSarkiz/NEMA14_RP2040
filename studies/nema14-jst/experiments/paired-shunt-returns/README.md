# NEMA14 JST paired motor-driver returns

Both current-sense ground returns reach the A4988 exposed pad at 0.60 mm width on the exported board. The grounded end of R_SA uses a 4.502 mm route and R_SB uses a 4.986 mm route. Each route meets the 5 mm engineering target in XY. The measurement excludes barrel depth. The two returns share the inner1 ground plane. Thermal behaviour, inductance and first-article fit remain to be tested.

[Top PCB](top.svg) · [Bottom PCB](bottom.svg) · [Motor assembly](motor-routing.png) · [Driver stencil comparison](driver-stencil.svg)

| Measurement | [Phase-A control](../shunt-return-routing/) | Paired returns |
| --- | ---: | ---: |
| Complete nets out of 70 | 54 | 54 |
| Refilled KiCad unconnected items | 34 | 34 |
| Native shorts / clearance violations | 0 / 0 | 0 / 0 |
| Gerber shorted net groups / named copper clearance errors | 0 / 0 | 0 / 0 |
| Through vias, each with a 0.30 mm drill | 217 | 218 |
| Phase-A driver drill to nominal paste | 0.032 mm | 0.129 mm |
| Phase-B driver drill to nominal paste | — | 0.110 mm |

### Copper, stencil and assembly

The original PD_VBUS trace stays in place. A new 0.45 mm LOGIC_IN feed joins the D_DATA cathode to the existing buck input through one 0.45/0.30 mm via. The previous bottom-layer feed and its two redundant vias were removed. A local flash-select detour provides clearance for the phase-B source barrel. The new nominal XY paths from D_PD and D_DATA cathodes to buck VIN measure 31.301 and 14.682 mm, previously 34.089 and 40.384 mm. The path computation follows contacting same-net copper and excludes barrel depth. All 52 original ground barrels preserve every screened pairwise ground connection at 0, 0.20, 0.30, 0.45, 0.60 and 1.00 mm on plotted inner1.

Only the driver's exposed-pad stencil changed. Two top openings separated by a 0.520 mm web preserve the prior 5.01758 mm² total paste area and its centroid. Coverage is 49.0% of the 3.20 mm square land. The smallest aperture-to-land-edge margin is 0.121 mm. Fresh Gerber and Excellon readback confirms both 0.30 mm driver drills clear the paste and both are exposed by top solder mask. The review-only SK overlay identifies exactly two plated drills and no unplated holes. Before release, confirm selective nonconductive epoxy fill, planar copper cap, finished flatness, stencil thickness, registration and the exact production stack. An existing top-mask exposure at (11.1646, 2.3198) mm is still present. The overlay marks only the two driver vias.

All 218 vias have lands of at least 0.45 mm and complete nominal rings on all four copper plots. The minimum nominal annular ring is 0.075 mm. The plots contain 356 top paste apertures and zero bottom apertures. All 106 source and PCB component references and 374 schematic source pins match the control. The 96 fitted CAD components are on top. The bottom keeps the DNP encoder and seven bare test points. The 35 mm enclosure, USB and JST openings, four screw positions and all fitted body locations match the control used in the 37 closed-case motion checks. The source builder still reports the two bounding-box overlap warnings at R_SHUNT_A/C_IADC_B and C_TEMP/D_PWR. The supplier-body checks on this placement show positive clearance. The motor rear attachment and actual harness motion need physical verification.

### Coordinated router result

Capacity Autorouter 0.0.1169 received seven requests with 419 fixed paths on a separate candidate that reopened local sections of PD_VBUS and LOGIC_IN. The trial considered a different 4.291 mm return near the driver's pad edge. The native request SHA-256 is `114e2257771d21d76e978c1eadc55c20020a620f6f6012031d4db57898e71c80`. The 90-second, effort-2 run reached joint DRC repair, then hit its memory cap after 29.8 seconds. A version-identical diagnostic replay captured five new trace paths before power-width expansion and zero changes to preloaded paths. It reached its 2,250,000 KiB cap after 46.7 seconds. Neither run produced a finished solution. After extracting the replay, install the locked dependencies with `npm ci`. The original invocation is `bun route.ts input.srj.json router 90 2`. Run `bun trace-checkpoint.ts input.srj.json capture 90 2` for the diagnostic paths, using the recorded memory limits.

The saved intermediate contains 56 native short findings and 265 clearance findings. KiCad independently reports 65 shorting items and the Gerbers connect 22 named nets into one shorted group. Applying the required widths to the same centre lines yields 65 native shorts and 478 clearance findings. The temporary 0.16 mm power traces had not reached width expansion. The D− and D+ paths measure 37.49 and 2.12 mm respectively. The voltage-rail workaround and motor returns in this board were reconstructed and checked separately. [Input, intermediate paths and rejection evidence](router-replay.zip)

### Remaining release gates

The PCB still has 16 incomplete physical nets, including USB D+/D−, motor outputs, the RP2040 core feed, other supply and control terminals. The existing 16 routed USB segments have ground reference in the plots. The complete pair, selected 90 Ω stack and Kelvin branches remain open. KiCad reports 116 footprint-library notices and 34 unconnected items. All 59 locality targets pass. The release checker still fails its predefined sense corridors and overall continuity. The direct measurements above apply to the two drawn return paths. The open production checks include process qualification and hardware verification.

From the study directory run `bun run compact:paired-returns /tmp/paired-returns.json`, then `python experiments/paired-shunt-returns/check-plots.py /tmp/paired-returns.json /tmp/paired-returns-plots --plot` with the repository's geometry and CAM dependencies. The exact board SHA-256 is `5b38c29f8305cbb7a3062b90afda31fd26d0a76edc7b015938c4b3eadd5cb654`. [Measured results](review.json) · [Engineering Gerbers, drills, KiCad and checks](engineering-checks.zip)
