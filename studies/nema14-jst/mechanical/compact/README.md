# NEMA14 JST compact service study

[Flat-top enclosure, matched Motorcontrol reference views and print checks](flat-top.md)

![Dimensioned motor access comparison](compact-access.png)

The standard SHR-04V-S housing seats 0.47 mm inside the +X face. The board-mounted SM04B-SRSS-TB points outwards at (12.62, −4.00) mm. With the lid installed, two smooth parallel tips grip 1.65 mm of plastic, draw the housing straight out 10 mm, and push on its rear shoulders for reinsertion. This design requires a suitable service tool. Extraction force, available friction on the unmodified housing and the installed harness slack need a bench test. [JST SH catalog and drawings](https://www.jst.com/wp-content/uploads/2025/06/eSH.pdf#page=2)

| Access choice | Opening | Area removed |
|---|---|---:|
| Previous finger window | 15.5 × 7.3 mm | 112.29 mm² |
| Standard throat with two fingertip scallops | 5.8 × 3.6 mm center with two 5.8 × 7.3 mm scallops | 98.51 mm² |
| Selected service-tool relief | 5.8 × 3.6 mm R0.20 throat, expanding to 7.4 × 2.2 mm R0.15 across the tips | 24.35 mm² |

The nominal housing proxy is 5 × 5 × 2.8 mm. With a 0.10 mm loss on each cut edge and ±0.20 mm independent Y/Z error, the rounded throat leaves **0.059 mm** at the limiting housing corner and **0.100 mm** for the open jaws. Tips are 0.55 × 1.20 mm with 0.25 mm release travel per side. The modeled shoulders clear the wires by 0.25 mm. Fixed-component bounds give 0.35 mm to the nearest header feature and 1.85 mm from the moving housing to its nearest other fitted part. The wall retains 4.55 mm to the crown, 1.10 mm to the local cover seam below and 9.8/17.8 mm to the adjacent ends. These are geometric margins. Test the actual parts, wall process and tool before selecting production dimensions.

A finger-operated window gives up most of the wall area saved. A permanent pull aid adds a part and needs a verified retention feature. The optional SHR-04V-S-B housing has approximately 7 mm-wide grip tabs, with a different profile. The design and coupon assume the plain housing. Tab vertical position, withdrawal clearance, mating harness availability and tool compatibility require separate verification.

### Enclosure and PCB

The case is 35.0 × 35.0 mm outside with 1.5 mm nominal walls. The four-layer, 1.6 mm PCB is 31.4 × 31.4 mm with 0.30 mm nominal side clearance. Two short A screws attach the base to the receiver. Two long B screws on the opposite diagonal pass through lid, the PCB's two Ø4.4 holes, rigid sleeves and base. The 26 mm bolt square is centered. B positions are (−13,+13) and (+13,−13). PCB edge stops and underside ribs react plug loads. The center relief reserves space for the optional bottom encoder. The two C165948 USB-C receptacles face +Y at 15.1 mm pitch. Equal 12.0/12.7 mm overmold proxies leave 3.1/2.4 mm between seated bodies against the provisional 2.0 mm screen. Panel openings are 13.4 mm apiece with a 1.7 mm web. Actual kit plug width, shoulder setback and fully-seated profile remain unmeasured.

The gray receiver is a **bench fixture**. The 14HM11-0404S C14 drawing verifies four M3 threads on the shaft face at 26 ±0.2 mm pitch. To mount on the rear, measure hole centers against the shaft axis, thread size and usable depth, cap screws or protrusions, encoder/shaft boss diameter and height, and lead-exit position and direction. The lead proxy uses 7 mm straight and a 6 mm centerline bend. Reserve about 12.93 mm beyond +X seated and 22.93 mm when unplugged, plus space to operate the actual tool.

### Electrical integration and verification

The controller derives from the [frozen NEMA14 WAGO source](https://github.com/AnasSarkiz/NEMA14_RP2040_V2/tree/1bedc87e95d88da2487e9e01c44a7dc101105816). The compact access predecessor was local commit `38178b2`. The four motor pins remain 1 black A+, 2 green A−, 3 red B+, 4 blue B−. Two 50 mΩ shunts, both INA240A1 PW channels, 100 Ω/10 nF filters, GPIO26/27 sensing and eight authored power/Kelvin branches remain present. The optional bottom encoder, its top DNP capacitors, seven paste-free bottom probe points and mirrored square bottom ts logo remain in the board. [Electrical and mechanical comparison against the earlier project entry](checks.json)

The native output contains 70 named nets and 336 connected pin/net assignments. Two checked local V3V3 traces and zero vias are present. Routing, physical Kelvin pickup, copper connectivity and fabrication checks remain open. Native placement reports two USB courtyard overhangs of 0.72 mm. The swept housing, tool and cable clear the fastened enclosure in the nominal geometry. An intentional 0.512 mm³ intersection verifies that the collision test detects contact. [Native placement](placement.json) · [Solid checks](solid-checks.json) · [Native 3D loader checks](viewer-check.json)

### Reproduce and inspect

From the JST project directory run `bun install --frozen-lockfile`, then `bun run compact:check`. Use `bun run compact:cad` with OpenSCAD and Python Pillow to regenerate review images, native assembly and wall coupon. Rebuild posed electronics meshes as needed with `python3 mesh.py --model-cache <directory>` inside this directory. [CAD assembly source](assembly.scad) · [Native assembled board](assembly.circuit.json) · [Unpowered alignment PCB](coupon.tsx) · [Wall coupon](wall-coupon.stl)

The unpowered coupon carries both USB-C receptacles, the side-entry JST and both 4.4 mm mounting holes. The native comparison checks all 44 connector and mounting features against the freshly built board. It checks the footprint pattern and board outline. Plug grip, actual cable interference and tool access require the assembled case. Use the wall section and unpowered coupon with the actual crimped plug and tool. Check full seating, jaw purchase, controlled release and reinsertion with the case fastened. Measure printed aperture, cable exit, required plug force, jaw slip and any wire contact. The optional tabbed plug, motor rear attachment and real USB cables have separate fit checks.
