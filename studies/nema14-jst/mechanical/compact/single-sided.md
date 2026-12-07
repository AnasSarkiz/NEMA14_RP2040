# NEMA14 JST single-sided assembly

The 31.4 × 31.4 mm compact controller now defaults to a top-only assembly. The bottom contains the unpopulated AS5600 at the motor axis and seven exposed probe pads for 3V3, GND, SWDIO, SWCLK, RUN, BOOT and BOOT GND. Both encoder capacitor footprints are top-side DNP. The four copper layers remain available for routing. [PCB top view](single-sided-top.svg) · [Fitted 3D view](single-sided-fitted.png) · [Measurements](single-sided-results.json)

The frozen NEMA14 WAGO source has 98 top-side fitted parts, two top-side DNP footprints and six bottom-side DNP footprints. The compact board retains the same 106 component identities and pin functions with the three previously approved connector substitutions. The two encoder capacitors are DNP on the NEMA14 JST. Its two additional bottom probes are the existing BOOT and BOOT GND footprints moved to the underside from the WAGO configuration. [Frozen NEMA14 WAGO source](https://github.com/AnasSarkiz/NEMA14_RP2040_V2/tree/1bedc87e95d88da2487e9e01c44a7dc101105816)

## Assembly checks

- 96 fitted top-side parts and zero fitted underneath. The front and back Gerber stencil plots contain 355 and zero paste objects respectively. The two USB receptacles retain their eight through-board shell anchors with top-side paste. Solder fill and the top-only reflow process need assembly review.
- All 374 physical lands and all 336 assigned terminals are present. The component inventory and every logical pin assignment match the previous compact board. The seven schematic sheets contain 106 symbols with no overlapping symbol boxes.
- Native placement reports only the two intended 0.72 mm overhangs at the USB mouths. The closest same-side supplier courtyards are 0.020 mm apart. All 4,560 fitted-model bounding-box pairs are separated by at least 0.392 mm nominally. Manufacturing and placement tolerances still need review.
- The fixed power-USB courtyard overlaps the nominal screw-head circle by 0.120 mm in plan. Its fitted shell bounding box clears the nominal circle by 0.580 mm. Actual head, tool and printed-part tolerances remain open. The roof clears the bulk capacitor by 0.799 mm. Both vertical LED rays are clear. The status LED side ray still hits the PD controller, beginning at 1.079 mm.
- The 35 mm flat-top enclosure, fixed port coordinates, two PCB holes and four diagonal screws are retained. All 37 modeled connector-motion checks passed. Actual kit plugs and motor rear attachment remain bench checks.

## Routing checkpoint

Six new 0.16 mm top traces serve I_A_ADC, I_B_ADC, I_B_RAW, SLEEP and VREG. Three nets are fully connected. The independent copper audit found no missing terminals, shorts or clearance violations. It found 67 open nets. KiCad found 260 unconnected items and 528 warnings about silkscreen or library footprints. The placement meets 27 of 59 electrical proximity targets. Single-sided placement, routing, silkscreen and assembly-process qualification remain in development.

Run these commands from the study directory to reproduce the candidate and its checks.

~~~sh
bun mechanical/compact/build-single-sided.ts /tmp/nema14-jst.circuit.json
python mechanical/compact/check-single-sided.py /tmp/nema14-jst.circuit.json
python scripts/inspect-copper.py /tmp/nema14-jst.circuit.json /tmp/nema14-jst-copper.json --development-clearance
~~~

The earlier two-sided routed checkpoint has its own explicit build switch. Its routing reports and dev.12 preview apply to that checkpoint. The hosted electrical release job also requires complete connectivity on the freshly generated single-sided board.
