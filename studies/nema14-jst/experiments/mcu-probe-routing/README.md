# NEMA14 JST MCU bypass and debug routing

The development board connects both local RP2040 bypass capacitors and retains the SWCLK test connection. Full-board native and Gerber checks still find 16 open nets. The [top PCB](top.svg), [bottom PCB](bottom.svg) and [measured results](review.json) correspond to the same board fingerprint.

| Measurement | Previous winding checkpoint | MCU bypass checkpoint |
| --- | ---: | ---: |
| Fully connected nets in native copper and Gerbers | 54 of 70 | 54 of 70 |
| Refilled KiCad unconnected items | 40 | 38 |
| Native shorts / copper-clearance violations | 0 / 0 | 0 / 0 |
| Measured Gerber shorts / clearance violations | 0 / 0 | 0 / 0 |
| Plated through vias | 210 | 210 |
| Fitted top / bottom components | 96 / 0 | 96 / 0 |

## Routing and probe coordinate

R_XOUT moves 0.20 mm left to (−0.545, 3.380) mm. Two top-side 0.24 mm routes connect DVDD23 to C_DV23 over 2.100 mm and IOVDD22 to C_IO22 over 1.930 mm. The measured continuous copper passage between each pair of land centres is 0.200 mm, including the MCU lead. The two capacitor grounds retain their existing ground barrel. Both local supply islands still need their upstream feeds.

The existing 1.10 mm diameter bare SWCLK pad moves from (1.00, −9.55) to **(4.55, 2.75) mm** in native board coordinates. An existing probe fixture would need a 12.80 mm coordinate change. The test point keeps its original schematic identity and bottom-side, paste-free footprint. A 1.80 mm diameter perpendicular bench-probe model clears the optional encoder courtyard by 0.950 mm. The land clears other bottom copper by at least 0.523 mm and the bottom silkscreen by 1.477 mm. These access measurements apply to a bare board on the bench. Physical probe, fixture and first-article testing remain open.

Relocating the clock via and rerouting the inner2 temperature clock lets SWCLK reach its test point in 1.483 mm of top copper and 1.702 mm of bottom copper. The via uses a 0.45 mm land and 0.30 mm drill. The inner1 ground plane has an antipad at the new site. All prior ground-barrel pairs retain their connections at each of the six 0–1.00 mm copper-width screens. A comparison route to the old test-point location passed continuity and DRC but lost 49 ground-barrel pairs at the 0.30 mm width screen.

## Verification

The board source, part roles and final schematic match the previous checkpoint. All 106 WAGO references and numbered pin assignments passed the project parity check. All 59 placement targets passed. The minimum modeled separation across 4,560 fitted-body pairs is 0.522 mm. The bottom has the optional DNP encoder and seven bare test points. Gerber readback found 355 top paste openings and zero bottom paste openings. The 210 plated via drills measure 0.30 mm nominal, with complete prescribed rings on all four layers.

The Gerber reader checked all 108 native terminal groups, including both local bypasses and the debug test point. The refilled KiCad report retains 116 footprint-library warnings. The connector assembly passed all 37 modeled motion checks with the lid and four screws installed. Rear motor fastening, first-article fit, actual USB impedance and the selected fabrication process still require verification. USB data, motor-drive and sense paths, rail feeds and other signals remain incomplete.

From the study directory, use `bun run compact:mcu-probe /tmp/nema14-jst-mcu-probe.json` with the frozen dependencies and Bun 1.4.2. The output SHA-256 is `65923c3ce9da77655bbb6c9693a0ef83fa2bf0c280304d813a1445a335320dcc`. The [review archive](manufacturing-review.zip) contains the measured Gerbers, drills, checks, fixed-probe comparison and file hashes. The [previous winding checkpoint](../guarded-winding-routing/) retains its own source and evidence.
