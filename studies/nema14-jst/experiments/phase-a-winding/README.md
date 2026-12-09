# NEMA14 JST phase-A winding

This engineering checkpoint connects the motor connector’s A+ terminal to the phase-A shunt with 19.472 mm of 0.45 mm copper and four through-via transitions. It keeps the winding current out of both amplifier pickups. The original paired-return build remains available with `--paired-returns`. Fabrication is on hold.

![NEMA14 JST closed assembly from both ends and current top copper](motor-routing.png)

[Top PCB SVG](top.svg) · [Bottom PCB SVG](bottom.svg) · [Routing replay](router-replay.zip) · [Electrical engineering measurements and plots](engineering-checks.zip) · [3D review assembly, native circuit and STL](assembly-review.zip)

| Independent measurement | Paired-return control | Phase-A winding |
| --- | ---: | ---: |
| Physically connected terminal nets, native and Gerber | 54/70 | 55/70 |
| Refilled KiCad unconnected items | 34 | 33 |
| Native shorts / copper clearance violations | 0 / 0 | 0 / 0 |
| Gerber shorted groups / named-region clearance errors | 0 / 0 | 0 / 0 |
| Through vias with complete rings on all four plots | 218 | 224 |
| Top / bottom paste apertures | 356 / 0 | 356 / 0 |

All 224 native vias use a 0.30 mm drill and at least a 0.45 mm land. Drill readback matches all 224 positions. Each of the two phase-A shunt pads is required to connect its amplifier input to its power branch in the physical pad-cut test. All preserved terminal groups survive. All 54 original ground barrels retain the same pairwise inner1 connections at widths from zero through 1.00 mm. Both 0.60 mm shunt returns retain their 4.502 mm and 4.986 mm paths and the driver stencil has a 0.520 mm web. Selective filling, planar cap, stencil and stack still need process qualification.

### Coordinated routing experiment

Only R_PWR_LED changes placement, from (7.67, −4.47) mm to (−11.80, −1.00) mm. The optical LED, shunt, amplifier, four mounting positions and three receptacles retain their poses. The tscircuit Capacity Autorouter 0.0.1169 considered five connections around 411 preloaded paths. It returned all five in 15.35 seconds, using 1,048,720 KiB peak RSS. Its motor winding crossed the reserved ground layer with 95.845 mm of 0.16 mm copper. Enforcing the 0.45 mm width exposed five native shorts and 86 clearance errors. The repaired board reuses its top-side negative sense and amplifier ground paths. It replaces the winding, positive pickup and relocated resistor connection, restores status-indicator copper, and ties the local ground barrel into the output-capacitor ground. The indicator feed crosses inner2 without adding another pair of through vias.

To replay the isolated router, extract the archive in an empty directory, run `npm ci`, then `bun trace-checkpoint-dec8.ts input.srj.json router 90 2`. The input SHA-256 is `7b8b2477197356e778c15ad361a6ba4c1c92ae5223ab4b7c4b04396b75cc345d`. Both the full return and independently checked rejection reports are archived. From the existing study directory, `bun experiments/guarded-winding-routing/build.ts --phase-a-winding board.json` rebuilds board SHA-256 `a2b37362f5d70d4ae0f8caca27429d0dc35e99de48cf5ee8061a42b8e670a5c3`.

### Mechanical fit

The native assembly retains all 96 fitted parts on top, the bottom DNP encoder and seven bare test points. The closest pair of conservative supplier-body boxes has 0.522 mm nominal clearance. The moved resistor clears D_PD by 0.525 mm. Two diagnostic overlap warnings emitted during rendering correspond to actual separated supplier-body boxes with 11.299 mm and 15.902 mm gaps. The 96 authored footprint courtyards show no positive-area intersections. All 37 modeled closed-lid USB and JST motion checks pass with the four fasteners installed.

The original USB backing rib intersected the R_ENABLE supplier mesh by 0.03905 mm³. A 0.55 mm move toward −Y would clear the lid but puts the resistor courtyard over D_TVS and its copper too close to the TVS ground. Moving left instead intrudes on J_PD. The revised lid relieves only the inside corner beneath the USB backing rib. R_ENABLE now has 0.310 mm nominal clearance, with 1.940 mm of backing at the relief, 2.700 mm above it and 1.000 mm at the front web. All 96 fitted boxes clear the fastened enclosure, and the lid clears all components and the PCB throughout lowering. The closest conservative capacitor-box corner was 0.018 mm from the lid; its actual supplier geometry lies inside a convex hull with 0.670 mm clearance. The DATA USB shell has 0.250 mm nominal lid clearance. These values exclude manufacturing tolerances. [Case and connector measurements](case-fit.json)

Use the study’s normal OpenSCAD entry point with `-D phase_a_winding=true` to select this internal relief. From the study directory, `python experiments/phase-a-winding/build-assembly.py board.json assembly.circuit.json` builds the updated native 3D assembly from the exact routed PCB. The review ZIP includes that assembly, a metre-scaled glTF model with the motor, hardware, fully seated plugs and board, and the matched lid STL. The GLB displays installed geometry and board drills. The native circuit and PCB SVGs carry the individual copper routes. Rear fastening, anchored harness travel, printing accuracy, cable grip and fastening loads still require first-article verification.

### Remaining electrical work

Fifteen nets remain open: A_MINUS, B_DRV_PLUS, B_MINUS, DATA_VBUS, DIR, GND, PD_VBUS, PD_VHV, QSPI_SD0, STEP, USB_DM, USB_DP, V1V1, V3V3 and VREF. The phase-B positive pickup remains incomplete. The 16 existing USB segments are covered by the plotted ground reference, but the data pair and the 90 Ω stack check are still open. An existing isolated inner1 copper fragment remains near (1.45, 0.02) mm. The refilled KiCad report lists 116 footprint-library notices, with no other rule violations and 33 unconnected items. The electrical release gate remains open.
