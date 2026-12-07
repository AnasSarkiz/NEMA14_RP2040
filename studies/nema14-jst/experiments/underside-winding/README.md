# NEMA14 JST phase-B winding trial

The existing A4988 OUT2A trace and plated through via can feed shunt pin 1 from below. Moving the 50 mΩ shunt and the 100 Ω buzzer gate resistor to the measured positions makes room for 0.674494 mm of new 0.45 mm copper. The compact draft has 13 open joins. This trial has 14, so the public PCB and preview retain the draft placement.

![Existing driver trace and new underside connection to shunt pin 1](winding.svg)

| Refilled KiCad 10.0.8 board | Open joins | Shorts | Copper-clearance errors | Warnings |
|---|---:|---:|---:|---:|
| Compact draft | 13 | 0 | 0 | 524 |
| Underside winding with supply restored | 14 | 0 | 0 | 527 |
| Same trial with only the new winding cut | 15 | 0 | 0 | 528 |
| Same trial with only the new supply branch cut | 15 | 0 | 0 | 527 |

Cutting the winding adds one B_DRV_PLUS open. Cutting the 0.30 mm inner1 supply branch instead adds one V3V3 open. The branch is 10.357357 mm long. A 2.102650 mm, 0.60 mm wide top ground branch serves the relocated ground via, and a 0.788740 mm trace restores the buzzer gate connection. The inner1 ground fill remains one polygon and loses 8.724897 mm². The comparison found zero loss of existing ground coverage under the exported top USB segments. Their existing gaps and the board’s impedance and current-return requirements still need closure.

The four native supplier pad centers matched the KiCad trial within 0.000001 mm. The shunt and buzzer resistor bounding boxes clear the fastened enclosure by 2.525 mm and 2.801 mm. All 37 modeled connector motions passed with both new envelopes in the fixture. This measures nominal CAD clearance. Physical cable fit, fabrication tolerances and the rear motor mounting geometry remain unverified.

The driver-only trial leaves the load-side winding and both Kelvin pickups open. A four-layer search at 0.45 mm found no outgoing winding in the sampled fixed layout with the existing sense tracks reserved. A second placement brought both sense inputs within the 8 mm pad-distance limit, but refilled KiCad found 21 opens and 11 short findings at that placement. Neither trial qualifies for fabrication. [Exact results and footprint coordinates](measurements.json)

## Full winding and return-path trial

The second trial connects A4988 OUT2A to shunt pin 1 and shunt pin 2 to JST pin 3. The new load-side winding uses 0.45 mm copper throughout, with 4.436 mm on top, 61.075 mm on inner1 and 3.938 mm on bottom. Two 0.60 mm through vias have 0.30 mm drills. The displaced 0.20 mm sense wiring did not count toward the winding width.

| Refilled KiCad 10.0.8 result | Open joins | Ground opens | Shorts | Copper-clearance errors | Warnings |
|---|---:|---:|---:|---:|---:|
| Compact draft | 13 | 0 | 0 | 0 | 524 |
| Full winding before ground and gate repairs | 18 | 3 | 0 | 0 | 527 |
| Full winding with three ground bridges and one gate repair | 14 | 0 | 0 | 0 | 526 |
| Same repair with only the shunt-side load via omitted | 15 | 0 | 0 | 0 | 528 |

After refill, KiCad places the 362 ground pads, vias and track segments in a single connected group. Two top ground bridges measure 2.246 mm at 0.60 mm wide and 5.007 mm at 0.45 mm wide. The bottom bridge measures 1.548 mm at 0.60 mm wide. These measurements establish DC continuity. The 61.075 mm excursion across the inner1 ground layer still requires a shorter layout or return-path analysis for switching currents.

The route leaves the INA240 positive and negative inputs and the buzzer transistor gate disconnected. A 0.04 mm four-layer grid search with the winding, pads and vias fixed found no separate 0.20 mm shunt-land Kelvin routes or 0.16 mm gate route under the screened clearances. Shorter candidate windings of 19.202 mm and 31.216 mm would displace traces on seven and four nets respectively, including the buzzer gate. Those alternatives have geometric intersection counts only. The draft keeps its 13-open layout. [Load-side copper, cut control and physical pin groups](load-winding.json)

## Shorter four-layer winding

The shunt-to-JST route measures **31.216 mm**, with 10.232 mm on inner1 and three 0.60 mm through vias with 0.30 mm drills. The longer trial used 69.449 mm and 61.075 mm on inner1. The driver-to-shunt segment stays 0.674 mm long. Both winding segments are 0.45 mm wide.

Restoring DATA_PRESENT and part of the green status trace, then moving both buzzer resistors and the power indicator resistor, brought the short-route trial from 19 opens to 14. KiCad 10.0.8 reported zero shorts, zero copper-clearance errors and 533 warnings. Ground, the three buzzer-gate terminals and both power-indicator terminals each form one connected group. Cutting only the shunt-side load via produces a fifteenth open on B_PLUS. The green status path and the two independent INA240 shunt pickups remain open. The compact draft still has 13 open joins.

All eight pad centers on the four relocated supplier footprints matched the KiCad placements within 0.000001 mm. Their bounding boxes cleared the fastened fixture by at least 1.440 mm and all 37 modeled connector motions passed. The closest component-to-component gap among the four measured envelopes was 0.750 mm. These are nominal CAD results. The rear motor interface and production fit remain unverified. [Exact copper changes and measurements](short-load.json)

To reproduce this comparison, first run the driver-side replay below. Pass the resulting PCB and a new directory to each of these commands, then run the same refill and DRC on both outputs.

```sh
python experiments/underside-winding/short-load.py <trial>/compact.kicad_pcb <short-load>
python experiments/underside-winding/short-load.py <trial>/compact.kicad_pcb <short-cut> --cut-load-via
```

## Reproduce the copper checks

Start with the compact control PCB exported by circuit-json-to-kicad 0.0.284 and its matching KiCad project file. From the study directory, give each replay a new output directory.

```sh
python experiments/underside-winding/replay.py <export>/compact.kicad_pcb <trial>
python experiments/underside-winding/replay.py <export>/compact.kicad_pcb <winding-cut> --omit winding
python experiments/underside-winding/replay.py <export>/compact.kicad_pcb <supply-cut> --omit rail
python experiments/underside-winding/replay.py <export>/compact.kicad_pcb <full-winding> --load-winding
python experiments/underside-winding/replay.py <export>/compact.kicad_pcb <load-cut> --load-winding --omit load-via
```

Use a Python interpreter with KiCad’s pcbnew module. Run the following on each generated board with its project beside it.

```sh
kicad-cli pcb drc --refill-zones --format json --severity-all -o <directory>/drc.json <directory>/compact.kicad_pcb
```

The replay checks pin identities and positions, the diameter and drill of the moved via, and both original supply segments before saving. The geometry uses millimetres in the compact board’s top-view coordinate system. [Replay inputs](geometry.json)
