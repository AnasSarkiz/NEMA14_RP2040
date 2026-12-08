# NEMA14 JST single-sided assembly

The 31.4 × 31.4 mm compact controller now defaults to a top-only assembly. The bottom contains the unpopulated AS5600 at the motor axis and seven exposed probe pads for 3V3, GND, SWDIO, SWCLK, RUN, BOOT and BOOT GND. Both encoder capacitor footprints are top-side DNP. The four copper layers remain available for routing. [PCB top view](single-sided-top.svg) · [PCB underside and test pads](single-sided-bottom.svg) · [Fitted 3D view](single-sided-fitted.png) · [Measurements](single-sided-results.json)

The frozen NEMA14 WAGO source has 98 top-side fitted parts, two top-side DNP footprints and six bottom-side DNP footprints. The compact board retains the same 106 component identities and pin functions with the three previously approved connector substitutions. The two encoder capacitors are DNP on the NEMA14 JST. Its two additional bottom probes are the existing BOOT and BOOT GND footprints moved to the underside from the WAGO configuration. [Frozen NEMA14 WAGO source](https://github.com/AnasSarkiz/NEMA14_RP2040_V2/tree/1bedc87e95d88da2487e9e01c44a7dc101105816)

## Assembly checks

- 96 fitted top-side parts and zero fitted underneath. The front and back Gerber stencil plots contain 355 and zero paste objects respectively. The two USB receptacles retain their eight through-board shell anchors with top-side paste. Solder fill and the top-only reflow process need assembly review.
- All 374 physical lands and all 336 assigned terminals are present. The component inventory and every logical pin assignment match the previous compact board. The seven schematic sheets contain 106 symbols with no overlapping symbol boxes.
- Native placement reports only the two intended 0.72 mm overhangs at the USB mouths. The closest same-side courtyards are 0.010 mm apart. The closest conservative pair of fitted-body bounding boxes has 0.450 mm separation across 4,560 pairs. These are nominal dimensions before assembly tolerances.
- Top reference designators and 35 crowded outlines are on the assembly drawing. The physical top retains the buzzer polarity marks and supplier orientation features. Plotted ink on exposed copper and outside the outline is zero on both faces. The seven bottom probe legends and square ts mark passed readback.
- The fixed power-USB courtyard overlaps the nominal screw-head circle by 0.120 mm in plan. Its fitted shell bounding box clears the nominal circle by 0.580 mm. Actual head, tool and printed-part tolerances remain open. The roof clears the bulk capacitor by 0.799 mm. Both vertical LED rays are clear. The status LED side ray still hits the PD controller, beginning at 1.079 mm.
- The 35 mm flat-top enclosure, fixed port coordinates, two PCB holes and four diagonal screws are retained. All 37 modeled connector-motion checks passed. Actual kit plugs and motor rear attachment remain bench checks.

## Pick-and-place review

The [checked placement CSV](single-sided-positions-review.csv) contains exactly 96 fitted parts on top. All ten DNP footprints are absent. The KiCad CSV coordinates use millimetres, with the native PCB centre at (100, −100) and Y increasing upwards. The [export script](export-single-sided-positions.py) checks every designator, manufacturer part number, side, centroid and rotation against the native board. The pinned exporter represents eight USB shield paste apertures as anonymous top placements. Their coordinates match four plated anchors on each receptacle. The script removes only the verified paste helpers from the placement list. The eight apertures stay on the top stencil. The hosted assembly check compares the handed-off CSV to the freshly built board. Assembly-house rotation conventions, feeder setup and USB shield solder fill still require process review.

~~~sh
python mechanical/compact/export-single-sided-positions.py /tmp/nema14-jst.circuit.json path/to/compact.kicad_pcb /tmp/nema14-jst-positions.csv
~~~

## Routing checkpoint

The current candidate has 235 traces and 121 through vias. Both power-USB CC lines have 0.20 mm top copper. The two local ESD pass-through connections also have 0.20 mm top copper. Both ESD-to-connector and both resistor-to-MCU pin-distance targets pass. The dedicated inner1 ground plane is connected to the USB shell anchors and has 37 ground vias. Ground still has 14 separate terminal groups. The bottom RUN, SWCLK, SWDIO and BOOT pads now connect to their complete nets. The 3V3 test pad reaches the flash bypass capacitor and its flash supply pin. Its supply rail still has other open branches. Both bottom ground pads reach the main inner1 plane. The BOOT and SWCLK crossings use 19.308 mm and 11.447 mm of inner1 copper respectively. After their clearance cutouts, the main ground region measures 846.215 mm². Both existing USB data segments retain full-width adjacent ground.

The power-delivery configuration resistor, data-port CC1, optional encoder SDA, data-present divider and phase-B ADC signal now connect end to end. Nine additional ground escapes include both power-USB ground pins and the ESD bypass capacitor. A 0.05 mm move brings the buck input capacitor within 3.952497 mm of VIN against its 4 mm pad-distance target. The buck output capacitor has a 0.45 mm direct top-side connection to the inductor. [Measured pin distances and trace widths](single-sided-results.json)

Fifteen new 0.25 mm top-side branches join 3.3 V pins and passives. Independent Gerber readback measures 31 remaining 3.3 V terminal groups, down from 46. The RP2040 TESTEN pin now reaches an existing ground via. Three nearby MCU bypass capacitors share a new 0.45 mm pad and 0.30 mm drilled ground via. Their 0.20 mm top branches measure 2.267, 0.532 and 0.485 mm. Ground falls from 18 terminal groups to 14. A 0.45 mm top trace joins regulator VIN and EN, reducing LOGIC_IN from five groups to four. The input supply, bulk connection and regulator output loop still need routing.

The 0.23 mm top trace from the regulator BST pad to the bootstrap capacitor measures 0.934 mm. Its SW-to-capacitor branch measures 0.864 mm at the same width. The high-current SW-to-inductor trunk remains open. The bootstrap and MCU bypass capacitors now lie across the board in two parallel rows. Distances from their assigned pads to BST, SW and RP2040 IOVDD42 measure 2.415, 2.305 and 3.205 mm against respective 3.0, 4.0 and 3.5 mm limits. The flash data and data-present connections remain continuous after rerouting.

Native copper and Gerber readback agree on 32 fully connected nets and 38 still open. Neither check found a short or copper-clearance violation. Every via drill is 0.30 mm. There are 82 vias with 0.60 mm pads and 39 with 0.45 mm pads. All 484 annular rings and all 121 drills matched the plots. The minimum nominal annulus is 0.075 mm and needs fabrication-process acceptance.

KiCad found 111 unconnected items and 116 supplier-footprint library warnings. It reported zero copper and silkscreen DRC violations. The placement meets 46 of 59 electrical targets. Remaining work includes the two 0.60 mm driver sense returns, crystal and flash placement, power distribution and the complete USB data pair. The current ground-reference screen covers just the two fitted ESD bridge segments. Controlled impedance, the selected four-layer stack, stencil and actual assembly require qualification.

Run these commands from the study directory to reproduce the candidate and its checks.

~~~sh
bun mechanical/compact/build-single-sided.ts /tmp/nema14-jst.circuit.json
python mechanical/compact/check-single-sided.py /tmp/nema14-jst.circuit.json
python scripts/inspect-copper.py /tmp/nema14-jst.circuit.json /tmp/nema14-jst-copper.json --development-clearance
~~~

The earlier two-sided routed checkpoint has its own explicit build switch. Its routing reports and dev.12 preview apply to that checkpoint. The hosted electrical release job also requires complete connectivity on the freshly generated single-sided board.
