# NEMA14 JST phase-B driver and current-sense routing

**Development checkpoint.** The phase-B driver now reaches its shunt over 11.796 mm of 0.45 mm copper. Each of the four amplifier pickups reaches its winding only through the correct physical shunt pad. The NEMA14 JST board still has 14 open nets.

![Closed motor assembly, shaft face and current top copper](motor-routing.png)

[Top PCB SVG](top.svg) · [Bottom PCB SVG](bottom.svg) · [Three-dimensional motor and board assembly](assembly-review.zip) · [Native, KiCad and manufacturing plots](engineering-review.zip) · [Measurements](review.json) · [Preceding coordinated tscircuit autorouter inputs and failures](../coordinated-critical-access/README.md)

| Measurement | Phase-A control | Phase-B driver checkpoint |
| --- | ---: | ---: |
| Fully connected nets, native and plotted | 55 / 70 | 56 / 70 |
| Refilled KiCad unconnected items | 33 | 31 |
| Native shorts / clearance errors | 0 / 0 | 0 / 0 |
| Gerber shorted net groups / named clearance errors | 0 / 0 | 0 / 0 |
| Plotted through vias / matched drill positions | 224 / 224 | 230 / 230 |
| Ground barrels | 54 | 54 |
| Top / bottom paste openings | 356 / 0 | 356 / 0 |

The two input traces enter the phase-B INA240 together, using separate 0.20 mm traces and two 0.45 mm via lands. The temperature-data path now joins the sensor, RP2040, pull-up and bottom DNP encoder. The buzzer gate, indicator, voltage-sense and upstream power paths diverted for these escapes retain their previous terminal groups. The native copper and Gerber checks compare every terminal group from the phase-A control, including groups on nets that remain open elsewhere. Positive phase-B winding current, sense voltage and power polarity retain their original source roles and pin assignments.

### Ground and assembly changes

The bottom bare ground test point moved from (−3.00, −9.55) to (−3.40, −7.65) mm. A bed-of-nails fixture would need a **1.942 mm probe move**. The previous ground barrel at (−1.495, −10.800) mm occupied the driver's only demonstrated standard-via escape. The revised board preserves 53 ground barrels at the same coordinates. The replacement at (−8.019, −12.027) mm contacts a 0.375 mm top-side ground trace and the inner ground plane. Moving an indicator via by 0.506 mm recovered a constriction in that plane.

The independent Gerber check compares all 54 ground sites at their documented positions, with the relocated barrel matched explicitly. All prior pairs survive at each screened web width: 1,431 pairs at 0.00, 0.20 and 0.30 mm, 1,378 at 0.45 mm, 946 at 0.60 mm, and 235 at 1.00 mm. This measures planar copper connectivity. Ground impedance and thermal behavior still require qualification. A detached 0.1080 mm² inner1 foil island with no terminal or barrel was removed and checked in the emitted plots.

All 96 fitted components retain their CAD poses and are on top. The native design retains 106 component references and the same source ports, traces and nets as the NEMA14 WAGO-derived control. The underside retains the DNP encoder and seven bare test points. The 35 × 35 mm enclosure and three connector positions are intact. A fresh closed-lid check passes 37 motion tests with the four fasteners installed. The two USB-C sample envelope sizes and slim-tool JST grip remain assumptions about the actual kit. Motor rear mounting and anchored cable service still require a first article. The native 3D assembly includes the routed board, motor, two enclosure pieces, fasteners, seated USB plugs and harness. The GLB shows component envelopes and the board’s plotted holes. The PCB SVGs carry the copper detail.

### Rebuild and release status

From the study directory, run `bun experiments/guarded-winding-routing/build.ts --paired-driver-inputs board.json`. The expected SHA-256 is `1773fe53b7bf39430cbafaca04c04fd45faf255c94a5030d919c4b9033566114`. The earlier `--phase-a-winding` entry point rebuilds the control. The draft PR workflow builds and checks the opt-in board from source.

The 14 open nets are A_MINUS, B_MINUS, DATA_VBUS, DIR, GND, PD_VBUS, PD_VHV, QSPI_SD0, STEP, USB_DM, USB_DP, V1V1, V3V3 and VREF. Sixteen existing USB data segments have full-width plotted ground coverage. The data pair is incomplete and the 90 Ω stack is unqualified. The original empty-corridor screen and overall electrical release remain open. The refilled KiCad report also lists 116 footprint-library notices. All 230 via holes are 0.30 mm with lands of at least 0.45 mm. Selective fill/cap, stencil, stackup, routing completion, fixture and physical fit remain release items. The public tscircuit package has not been updated for this checkpoint.

[Subsequent USB pair routing trial and measured bypass obstruction](usb-escape-study.md)
