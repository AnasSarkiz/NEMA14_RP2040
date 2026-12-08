# NEMA14 JST motor routing study

Both configurations build the same 31.4 mm board with 96 fitted top-side components, the bottom DNP encoder and seven exposed probes. Their KiCad placement files match the ordinary build byte for byte. The motor-current returns and SLEEP are connected in both configurations. The fifth selective fill enables the additional SENSE1 connection. [Ordinary build source](https://github.com/AnasSarkiz/NEMA14_RP2040/tree/f36a4ef09e1d28d2e95f467f5b716f205872d149/studies/nema14-jst)

| Measured on each board | Ordinary build | Four-fill trial | Five-fill trial |
| --- | ---: | ---: | ---: |
| Complete nets of 70 | 38 | 41 | 42 |
| GND terminals in main group of 88 | 86 | 88 | 88 |
| KiCad unconnected items | 79 | 75 | 74 |
| Native and Gerber shorted groups | 0 | 0 | 0 |
| Native and Gerber copper-clearance violations | 0 | 0 | 0 |
| Placement targets met of 59 | 46 | 46 | 46 |
| Through vias with 0.30 mm drills | 145 | 158 | 160 |

Both trial outputs retain full plots of each via pad on four layers, with a minimum pad diameter of 0.45 mm and a minimum nominal radial annulus of 0.075 mm. The two KiCad refills report only 116 supplier-footprint library warnings in their violation lists. The unconnected items above are tracked separately. The 28 open nets in the five-fill build include USB data, the motor phases and power distribution. The selected production stack, controlled impedance, copper weights, driver thermal performance, stencil, solder fill at the USB anchors, rear motor interface and physical harness clearance still need verification. [Five-fill native check](native-copper.json) · [Five-fill plotted check](cam-readback.json) · [Four-fill plotted check](four-fill/cam-readback.json)

## Shunt connections

| Native copper segment | SENSE1, five-fill | SENSE2, both trials |
| --- | ---: | ---: |
| 0.28 mm top escape at the driver | 0.120 mm | 0.285 mm |
| Inner2 trace length and width | 2.019 × 0.60 mm | 2.984 × 0.45 mm |
| 0.45 mm top escape at the shunt | 0.627 mm | 0.489 mm |
| Total trace length excluding barrel height | 2.766 mm | 3.759 mm |

Each net joins the A4988 sense pin to pin 1 of its corresponding shunt through two 0.45/0.30 mm vias. The five-fill geometry locally reroutes the 3.3 V inner2 connection at its existing 0.45 mm width. A local bottom-layer flash-select detour retains its endpoints and 0.16 mm width. The manufacturer's accepted plating thickness and current/temperature margin for the barrels and short driver escapes remain open. SENSE1 stays open in the four-fill layout. [Five-fill drill and trace measurements](overlay/sense-vias.json) · [Four-fill measurements](four-fill/overlay/sense-vias.json)

![Comparison of plotted SENSE1 and SENSE2 driver vias](driver-toe.svg)

The SENSE2 driver drill clears top mask and paste by 0.1104 mm. Its shunt drill clears the nearest top mask opening by 0.2754 mm. On the five-fill board, 11.95% of the new SENSE1 driver drill disk overlaps the plotted lead paste and top mask opening. Its shunt drill clears the top mask by 0.3018 mm. Both measurements use actual plotted drill positions. The bottom mask covers all four sense drills.

The nearest new sense via is the SENSE1 shunt via. Its pad edge is 0.8998 mm from the JST courtyard. The new native board was combined with the existing 30 enclosure and motor records, and all 96 populated supplier meshes were rebuilt from their pinned sources. The closed-lid test found zero intersection in all 37 modeled USB and JST motions with the hardware installed. The deliberately oversized USB control intersected the case by 36.005 mm³. The test covers its specified plug shapes, tool and tolerances. Kit overmolds and motor rear threads still need physical verification. [Closed-case motion readback](closed-case-motion.json)

## Phase-B amplifier connections

An optional build adds both shunt-to-INA240 voltage pickoffs. KiCad unconnected items fall from 74 to 72. Both winding-current connections remain open. [Exact routes and copper checks](phase-b-pickoffs/README.md)

A further option completes B_PLUS from the motor JST to its shunt and amplifier. It reaches 43 of 70 complete nets and passes the shunt-pad cut test on the connector side. [Motor connector route and checks](phase-b-power/README.md)

## Motor current returns and control

The separate R_SA and R_SB ground paths measure 4.565 mm and 4.218 mm, both at 0.60 mm width. They join general ground inside the driver exposed pad. The overlap with the ground plane outside that pad is zero for each strip. The two shunt-side via annuli sit 0.085 mm inside the copper land edge at their closest point, and the complete drill disks lie under top paste. Both driver exposed-pad annuli clear the nearest paste by 0.1073 mm and 0.1109 mm. [Dedicated path measurements](paths.json)

![Top shunt lands and inner-layer return paths](motor-returns.svg)

The SLEEP route measures 17.284 mm on inner1 and 8.122 mm on bottom plus its top escapes. All three SLEEP terminals are connected. The bottom trace requires no underside assembly. USB ground-reference coverage survives on all five measured segments. The shunt-to-driver placement distances are 3.771 mm and 3.906 mm against the 4 mm screen. [SLEEP route measurements](sleep-route.json) · [Placement results](locality.json)

## Selective fill for review

Each build has its own auxiliary sk layer. Every flash was read back at the plotted Excellon origin and matches exactly one plated drill and zero nonplated drills. The four-fill layer marks two shunt ground pads and two driver exposed-pad sites. The five-fill layer also marks the SENSE1 lead toe. Both builds have zero exposed via drills on the underside. [Five-fill readback](overlay/fill-readback.json) · [Four-fill readback](four-fill/overlay/fill-readback.json)

Draft manufacturing remark for the selected configuration only. Selectively epoxy-fill and planar copper-cap every hole marked on its auxiliary sk layer. Confirm registration, annular ring, cap flatness and stencil performance at the lead and shunts for the exact production stack before release. These are development outputs.

## Reproduction

Run from the NEMA14 JST study directory with the dependencies used by the compact board. The trial builder verifies the baseline copper source hash and the byte hash of its native output. The complete-connectivity commands return a failure until all nets connect. To reproduce the four-fill alternative, add `--four-fill` after the build output path and use a separate plots directory.

~~~sh
trial=experiments/shunt-placement-returns
bun "$trial/build.ts" /tmp/nema14-motor-ground.json
python mechanical/compact/check-single-sided.py /tmp/nema14-motor-ground.json --positions mechanical/compact/single-sided-positions-review.csv
python scripts/inspect-copper.py /tmp/nema14-motor-ground.json /tmp/nema14-native.json --preserve-joins mechanical/compact/single-sided-routed-groups.json
python scripts/measure-locality.py /tmp/nema14-motor-ground.json /tmp/nema14-locality.json
python scripts/check-critical-paths.py /tmp/nema14-motor-ground.json /tmp/nema14-critical.json "$trial/reservation.json" --routed
python mechanical/compact/check-cam-export.py /tmp/nema14-trial-plots --board /tmp/nema14-motor-ground.json --preserve-joins mechanical/compact/single-sided-routed-groups.json --measure-single-sided-power --require-clean-silkscreen
python "$trial/check-paths.py" /tmp/nema14-motor-ground.json /tmp/nema14-measured-returns.json
python "$trial/check-fill.py" /tmp/nema14-motor-ground.json /tmp/nema14-trial-plots /tmp/nema14-trial-fill
~~~
