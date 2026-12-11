# NEMA14 JST phase-A motor-driver return

The 0.60 mm ground path from R_SA pin 2 to the A4988 exposed pad measures 4.502 mm in the plotted copper. This development candidate preserves every previously verified terminal group on the [regulator and filter board](../regulator-filter-routing/). The phase-B alternative narrowed an existing ground connection and remains a separate experiment in the router archive.

| Check | Previous board | This board |
| --- | ---: | ---: |
| Complete physical nets | 54 of 70 | 54 of 70 |
| Separate GND terminal groups | 4 | 3 |
| Refilled KiCad unconnected items | 35 | 34 |
| Native shorts / clearance violations | 0 / 0 | 0 / 0 |
| Gerber shorted net groups / named copper clearance errors | 0 / 0 | 0 / 0 |
| Through vias, each with a 0.30 mm drill | 213 | 217 |

## Measured copper

The phase-A route travels 0.677 mm on top and 3.824 mm on inner1, measured in XY between the shunt pad centre and the driver barrel. Its 0.60 mm width is covered on both Gerbers to 0.0002 mm numerical tolerance. Only the intended end drills intersect the strip. The source via has a 0.45 mm land. The driver via has a 0.60 mm land. All 217 vias have lands at least 0.45 mm and complete nominal rings on all four copper layers. The nominal minimum annular ring is 0.075 mm. Phase A shares the ground plane with other loads. The XY measurement excludes barrel depth and does not establish current capacity, transient response or inductance.

The VM monitor route and red indicator were reconnected around this return. All 50 original ground via centres retain their previous connections at six screened ground widths from 0 to 1.0 mm. Native and plotted copper both show 16 incomplete nets. KiCad lists 116 footprint-library notices and 34 unconnected items. All 59 placement-locality targets pass. The critical-path and full CAM release checks remain open.

## Assembly and manufacturing review

All 106 references, 374 source pins and 70 source nets match the previous board. The fitted bodies, pads, courtyard placement and case interface retain the geometry used for the prior 37 closed-lid service sweeps. All 96 fitted components are on top. The bottom keeps the DNP encoder and seven bare test pads. The plots contain 355 top paste apertures and zero on the bottom. The placement renderer still reports two bounding-box overlaps at R_SHUNT_A/C_IADC_B and C_TEMP/D_PWR. The control’s supplier-body check measured positive separation. Cable fit and rear mounting need physical confirmation. The motor drawing shows the M3 threads on the shaft face.

The new driver drill is exposed by top mask and clears the nominal paste aperture by just **0.0317 mm**. Review-only `sk.gbr` marks that new drill at the plotted Excellon coordinates (−3.5670, −12.4339) mm. Its single flash matches exactly one plated drill and no unplated hole. The previous top-mask exposure at (11.1646, 2.3198) mm is also present. The review overlay identifies only the new driver drill. Selective epoxy fill, planar copper cap, actual stack, stencil and production tolerances still need process acceptance.

## Coordinated router run and phase B

Capacity Autorouter 0.0.1169 received the eight coordinated requests plus 410 fixed paths. It reached the high-density stage and returned no solution for the indicator restoration in 14.86 seconds with 1,156,008 KiB peak resident memory. The archive contains the exact input, version lock, command, outcome and status. After extracting its contents, run `npm ci` and `bun route.ts input.srj.json router 100 2`. The verified board includes the subsequent local repairs.

The separate two-return trial reopened the 0.45 mm LOGIC_IN track on inner1 and the bottom QSPI_SS escape. The phase-B strip measures 4.986 mm at 0.60 mm width. The driver drill is completely inside a nominal top paste opening. The inner1 rail detour breaks 40 previously connected ground-barrel pairs in the 0.60 mm screen and 19 pairs in the 1.00 mm screen. They all involve the same original ground barrel at (−1.4950, −10.8002) mm. Local copper refill and a 0.96 mm rail exclusion around that barrel did not recover the web in the geometry screen. Retain phase A while testing a rail path that clears the entire original web or a component move that frees the outer side of the shunt. The rejected trial is saved separately for replay. The nominal 5 mm return target is a placement and routing objective.

## Rebuild and review

From the study directory, build with `bun run compact:shunt-return /tmp/nema14-jst.json`. The verified Circuit JSON SHA-256 is `3391e09e4f278901af396f54e817474ed626589c7098f4ed79189608ccbeecf9`. The engineering archive includes the actual four copper layers, both mask and paste layers, plated and unplated drills, KiCad project and report, and the native, CAM, assembly and ground-width checks. The review-only via-fill overlay is separate from the production layers.

The remaining work includes the motor output and Kelvin connections, USB data pair and stack-specific 90 Ω verification, the RP2040 DVDD23 feed, and other open supply and control terminals. None of the included files is released for fabrication.

[Top PCB](top.svg) · [Bottom PCB](bottom.svg) · [Motor assembly](motor-routing.png) · [Measurements](review.json) · [Engineering checks](engineering-checks.zip) · [Router replay and rejected phase-B trial](router-replay.zip)
