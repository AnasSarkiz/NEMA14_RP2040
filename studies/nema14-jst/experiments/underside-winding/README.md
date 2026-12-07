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

The load-side winding from shunt pin 2 to the JST and both independent Kelvin pickups still need routing. A four-layer search at 0.45 mm found no outgoing winding in the sampled fixed layout with the existing sense tracks reserved. A second placement brought both sense inputs within the 8 mm pad-distance limit, but refilled KiCad found 21 opens and 11 short findings at that placement. Neither trial qualifies for fabrication. [Exact results and footprint coordinates](measurements.json)

## Reproduce the copper checks

Start with the compact control PCB exported by circuit-json-to-kicad 0.0.284 and its matching KiCad project file. From the study directory, give each replay a new output directory.

```sh
python experiments/underside-winding/replay.py <export>/compact.kicad_pcb <trial>
python experiments/underside-winding/replay.py <export>/compact.kicad_pcb <winding-cut> --omit winding
python experiments/underside-winding/replay.py <export>/compact.kicad_pcb <supply-cut> --omit rail
```

Use a Python interpreter with KiCad’s pcbnew module. Run the following on each generated board with its project beside it.

```sh
kicad-cli pcb drc --refill-zones --format json --severity-all -o <directory>/drc.json <directory>/compact.kicad_pcb
```

The replay checks pin identities and positions, the diameter and drill of the moved via, and both original supply segments before saving. The geometry uses millimetres in the compact board’s top-view coordinate system. [Replay inputs](geometry.json)
