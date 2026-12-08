# NEMA14 JST single-sided placement and routing

The compact 31.4 mm board has all 96 fitted components on top. Its underside contains the AS5600 encoder footprint marked do not place and seven exposed test pads. The two optional encoder capacitors are DNP on top. A manufacturing placement export contains exactly 96 top-side records. The exported stencil contains 355 top openings and zero bottom openings. All 106 WAGO reference designators and their physical pin functions were compared with the frozen inventory, including the approved connector substitutions. The side-entry motor JST pins 1 through 4 are A+, A−, B+ and B−.

[Checked placement file](top-placements.csv) · [Electrical and manufacturing readback](review.json)

## Routed development board

The source changes 86 top-side placements relative to the previous layout. Native pad measurements pass all 59 electrical distance targets. Independent native and Gerber geometry agree on **33 of 70 connected nets**, zero electrical shorts and zero copper clearance violations. The 99 plated vias have 0.30 mm drills and pads of at least 0.45 mm. All 396 annular rings were found across four copper layers. KiCad reports 147 unconnected items after refill and 116 library warnings. Nine conflicting top footprint outlines were retained on the assembly drawing. Both plotted legend layers pass.

The A4988 SENSE1 pin now connects to its current-sense resistor on top. Moving one ground via made room for the trace. The motor supply capacitor retains a 0.45 mm ground escape, with a new 0.60 mm pad and 0.30 mm drill. A comparison of physical terminal groups found every previous connection intact. SENSE2 and both shunt-to-driver ground returns still require routing.

USB CC1 and CC2 for the power connector are connected. The USB data pair still needs completion and impedance qualification. Motor outputs, driver ground returns, Kelvin paths and supply routing also remain open. The separate phase-B power trial retains 43 connected nets and passes 46 of the 59 placement targets. Its copper belongs to different component positions.

## Enclosure and population

The model keeps the 35 mm case, two same-edge USB receptacles, side-entry motor harness, four fasteners and two PCB holes. All 4,560 pairs of fitted supplier model envelopes were screened. Their smallest nominal separation is 0.522 mm. No fitted envelope intersects the lid, tray or fastening hardware. The temperature sensor clears the lid by 5.239 mm. All 37 connector and tool sweeps clear their modeled obstacles. The 12.7 mm and 13.0 mm USB bodies seat together with 1.95 mm between them. Both crown LED sightlines are clear. The power LED also has a clear side sightline.

The actual kit plugs, removal tooling and rear motor fastening interface still need bench verification. The motor supplier verifies shaft-face threads only. Bare copper, drill, mask and paste exports are for engineering review. Release remains blocked by open connections, the critical power/return geometry and stackup/process qualification.

[Component clearances](fitted-clearances.json) · [Connector motion](connector-motion.json) · [LED sightlines](led-sightlines.json)

## Reproduce

From the study directory, with its pinned dependencies installed, run the following. Use a new directory for the Gerber export. The full electrical release check returns a failure until the remaining electrical paths are routed.

~~~sh
trial=experiments/compact-locality-routing
bun "$trial/build.ts" /tmp/nema-locality.json
python scripts/measure-locality.py /tmp/nema-locality.json /tmp/nema-locality-distances.json
python scripts/inspect-copper.py /tmp/nema-locality.json /tmp/nema-locality-native.json --development-clearance
python mechanical/compact/check-single-sided.py /tmp/nema-locality.json --positions "$trial/top-placements.csv"
python mechanical/compact/check-cam-export.py /tmp/nema-locality-plots --board /tmp/nema-locality.json --report-only --require-clean-silkscreen --measure-single-sided-power
python scripts/check-critical-paths.py /tmp/nema-locality.json /tmp/nema-locality-critical.json --routed
~~~

Export the same native board using the pinned Circuit JSON to KiCad converter and run KiCad DRC with zone refill. Pass its JSON output as the penultimate argument below.

~~~sh
python "$trial/review.py" /tmp/nema-locality.json /tmp/nema-locality-native.json /tmp/nema-locality-plots/cam-readback.json /tmp/nema-locality-distances.json /tmp/nema-locality-drc.json /tmp/nema-locality-review.json
~~~
