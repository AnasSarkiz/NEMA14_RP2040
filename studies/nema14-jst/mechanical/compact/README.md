# NEMA14 JST compact service study

[Motor assembly and first routed copper](motor-routing.md) · [Closed-case access, tolerances and fit gauge](reach.md) · [Flat-top enclosure, matched Motorcontrol reference views and print checks](flat-top.md)

![Dimensioned motor access comparison](compact-access.png)

The standard SHR-04V-S housing seats 0.47 mm inside the +X face. The board-mounted SM04B-SRSS-TB points outwards at (12.62, −4.00) mm. With the lid installed, two smooth parallel tips grip 1.65 mm of plastic, draw the housing straight out 10 mm, and push on its rear shoulders for reinsertion. This design requires a suitable service tool. Extraction force, available friction on the unmodified housing and the installed harness slack need a bench test. [JST SH catalog and drawings](https://www.jst.com/wp-content/uploads/2025/06/eSH.pdf#page=2)

| Access choice | Opening | Area removed |
|---|---|---:|
| Previous finger window | 15.5 × 7.3 mm | 112.29 mm² |
| Standard throat with two fingertip scallops | 6.5 × 4.3 mm center with two 5.8 × 7.3 mm scallops | 101.24 mm² |
| Selected service-tool relief | 6.5 × 4.3 mm R0.20 throat, expanding to 8.1 × 2.5 mm R0.15 across the tips | 31.90 mm² |

The nominal housing proxy is 5 × 5 × 2.8 mm. With the expanded print, plug and registration allowances, the rounded throat leaves **0.200 mm** at the limiting housing corner and **0.150 mm** for the open jaws. Tips are 0.55 × 1.20 mm with 0.25 mm release travel per side. The modeled shoulders clear the wires by 0.25 mm. Fixed-component bounds give 0.35 mm to the nearest header feature and 1.85 mm from the moving housing to its nearest other fitted part. The wall retains 4.20 mm to the crown, 1.10 mm to the local cover seam below and 9.45/17.45 mm to the adjacent ends. These are geometric margins. Test the actual parts, wall process and tool before selecting production dimensions.

A finger-operated window gives up most of the wall area saved. A permanent pull aid adds a part and needs a verified retention feature. The optional SHR-04V-S-B housing has approximately 7 mm-wide grip tabs, with a different profile. The design and coupon assume the plain housing. Tab vertical position, withdrawal clearance, mating harness availability and tool compatibility require separate verification.

### Enclosure and PCB

The case is 35.0 × 35.0 mm outside with 1.5 mm nominal walls. The four-layer, 1.6 mm PCB is 31.4 × 31.4 mm with 0.30 mm nominal side clearance. Two short A screws attach the base to the receiver. Two long B screws on the opposite diagonal pass through lid, the PCB's two Ø4.4 holes, rigid sleeves and base. The 26 mm bolt square is centered. B positions are (−13,+13) and (+13,−13). PCB edge stops and underside ribs react plug loads. The center relief reserves space for the optional bottom encoder. Both C165948 USB-C receptacles face +Y. Under the documented allowances, two 12.7 mm grips leave 2.10 mm between them, a 12.7/13.0 mm pair leaves 1.95 mm, and two 13.0 mm grips leave 1.80 mm. The center web measures 1.0 mm at the nose and 2.7 mm behind it. The kit overmolds still need measurement. [Closed-case motion results](reach.md)

The gray receiver is a **bench fixture**. The 14HM11-0404S C14 drawing verifies four M3 threads on the shaft face at 26 ±0.2 mm pitch. To mount on the rear, measure hole centers against the shaft axis, thread size and usable depth, cap screws or protrusions, encoder/shaft boss diameter and height, and lead-exit position and direction. The lead proxy uses 7 mm straight and a 6 mm centerline bend. Reserve about 12.93 mm beyond +X seated and 22.93 mm when unplugged, plus space to operate the actual tool.

### Electrical integration and verification

The controller derives from the [frozen NEMA14 WAGO source](https://github.com/AnasSarkiz/NEMA14_RP2040_V2/tree/1bedc87e95d88da2487e9e01c44a7dc101105816). The compact access predecessor was local commit `38178b2`. The four motor pins remain 1 black A+, 2 green A−, 3 red B+, 4 blue B−. Two 50 mΩ shunts, both INA240A1 PW channels, 100 Ω/10 nF filters, GPIO26/27 sensing and eight authored power/Kelvin branches remain present. The optional bottom encoder, its top DNP capacitors, seven paste-free bottom probe points and mirrored square bottom ts logo remain in the board. [Electrical and mechanical comparison against the earlier project entry](checks.json)

Phase A now connects from U_DRV.OUT1A through the 50 mΩ shunt to the JST A+ land. OUT1B reaches the JST A− land. The shunt-to-A+ leg adds 37.816 mm of 0.45 mm copper and four 0.60/0.30 mm through vias. A 2.565 mm inner2 crossing keeps the inner1 ground connected. Each INA240 input senses its own shunt land, with zero measured shared copper outside either land. The adjacent B+ connector lead remains connected at 0.45 mm. [Phase A routing and shunt detail](a-winding-to-jst.png) · [Native, Gerber, drill and Kelvin checks](a-winding-to-jst-check.json)

In the preceding revision, U_DRV.OUT1A connected to R_SHUNT_A.pin1 on 20.487 mm of 0.45 mm copper, measured along track centerlines. The three tracks follow the POWER_A_DRV schematic branch through two barrels. The separate INA240 pickup joins only at the shunt land. Cutting the new barrel reopens the net. The inner1 segment removes 13.818 mm² of ground and leaves one connected ground polygon. At that point the A shunt-to-JST and B driver-to-shunt branches were open. [Winding drawing](a-winding.png) · [Native, Kelvin and artwork measurements](a-winding-check.json)

At the preceding motor breakout, both A4988 positive motor outputs received 0.45 mm top tracks to separate 0.60/0.30 mm through vias. The B track still stops at its via. R_SA moved to (4.30, −12.40) mm on the underside and R_SB to (1.80, −12.30) mm on top. Each sense pin reaches its resistor at 0.45 mm, and each resistor reaches ground at 0.60 mm. The original motor supply and voltage monitor stay connected. The rerouted green status trace measures 9.492 mm on inner2. At that commit, cutting either sense feed or the status trace raised the open count from 27 to 28. [Measured contacts and fault controls](driver-escape-check.json) · [Three-layer driver detail](driver-breakout.png)

The four-layer compact board connects 56 of 70 named nets, with 20 outstanding joins across 14 nets. The 445 trace records and 196 through vias include the completed TMP102 SDA route and the second buck output capacitor’s connection to the main 3.3 V supply. The USB power controller now joins the other eleven PD_VBUS contacts. The USB power diode connects the PD input to the regulator input through its correctly oriented anode and cathode. Each through via uses a 0.60 mm land and a 0.30 mm drill. Independent copper, Gerber and refilled KiCad measurements agree. [Controller escapes and short controls](pd-controller-check.json) · [Power diode polarity and short controls](power-diode-check.json) · [Sensor and capacitor measurements](sensor-and-output-check.json) · [Every open pad group](copper-audit.json)

The 31.4 mm board passes 39 of 59 electrical placement-distance targets. The assembly check moved the crystal clear of the USB center web. Both driver sense resistors pass the 4 mm pad-distance target. The planned top-to-inner1 return to the driver exposed pad remains unresolved. R_SA is on the bottom face. The R_SB corridor measures 5.338 mm against a 5 mm target and crosses other copper. The critical routing gate also requires the two wide ground returns, Kelvin pickups and a continuous USB reference. Fabricator stackup, impedance and CAM checks remain open. [Placement distances](locality.json) · [Critical routing results](critical-routing.json)

### Reproduce and inspect

From the JST project directory run `bun install --frozen-lockfile`, then `bun run compact:check`. Use `bun run compact:cad` with OpenSCAD and Python Pillow to regenerate review images, native assembly and wall coupon. Rebuild posed electronics meshes as needed with `python3 mesh.py --model-cache <directory>` inside this directory. [CAD assembly source](assembly.scad) · [Native assembled board](assembly.circuit.json) · [Unpowered alignment PCB](coupon.tsx) · [Wall coupon](wall-coupon.stl)

Use the wall section and unpowered coupon with the actual crimped plug and tool. Check full seating, jaw purchase, controlled release and reinsertion with the case fastened. Measure printed aperture, cable exit, required plug force, jaw slip and any wire contact. The optional tabbed plug, motor rear attachment and real USB cables have separate fit checks.
