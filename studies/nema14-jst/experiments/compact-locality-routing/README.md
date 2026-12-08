# NEMA14 JST single-sided placement and routing

The compact 31.4 mm board has all 96 fitted components on top. Its underside contains the AS5600 encoder footprint marked do not place and seven exposed test pads. The two optional encoder capacitors are DNP on top. A manufacturing placement export contains exactly 96 top-side records. The exported stencil contains 355 top openings and zero bottom openings. All 106 WAGO reference designators and their physical pin functions were compared with the frozen inventory, including the approved connector substitutions. The side-entry motor JST pins 1 through 4 are A+, A−, B+ and B−.

[Checked placement file](top-placements.csv) · [Electrical and manufacturing readback](review.json)

## Routed development board

The source changes 86 top-side placements relative to the previous layout. Native pad measurements pass all 59 electrical distance targets. Independent native and Gerber geometry agree on **44 of 70 connected nets**, zero electrical shorts and zero copper clearance violations. The 137 plated vias have 0.30 mm drills and pads of at least 0.45 mm. All 548 annular rings were found across four copper layers. KiCad reports 104 unconnected items after refill and 116 library warnings. Nine conflicting top footprint outlines were retained on the assembly drawing. Both plotted legend layers pass.

The SWDIO connection now reaches its bare underside probe from the RP2040 across top, inner2 and bottom copper. Three 0.45 mm pad / 0.30 mm drill vias carry the 0.16 mm trace. Gerber readback preserved every previously joined terminal group.

Three 0.30 mm supply traces join both buck output capacitors, the optional encoder supply lands, and the VREG input capacitor to the existing MCU supply island. This reduces the number of disconnected 3.3 V terminal groups from 46 to 43. The supply still needs distribution to the remaining groups.

The A4988 SENSE1 pin now connects to its current-sense resistor on top. Moving one ground via made room for the trace. The motor supply capacitor retains a 0.45 mm ground escape, with a new 0.60 mm pad and 0.30 mm drill. A comparison of physical terminal groups found every previous connection intact. SENSE2 and both shunt-to-driver ground returns still require routing.

Earlier routing connected BOOT_PAD, BUCK_BST, LED_R, MCU_DP, PD_GOOD, QSPI_SS, RUN, SWCLK, TEMP_SCL and TEMP_SDA. All previous terminal connections are retained. The largest connected ground group grew from 59 to 69 terminals. Both power-port CC nets are connected. Every one of the 17 routed USB segments has full-width adjacent ground in the Gerber readback. The remaining USB data connections, differential impedance and flash timing still need validation.

On the top layer, the measured copper width from the buck BST pin to its capacitor is 0.300 mm. The switch pin reaches the capacitor's other terminal through a measured 0.186 mm minimum copper width. The switch-to-inductor power connection remains open. Power distribution, motor outputs and the dedicated driver ground returns also need work. The A4988 SENSE2 escape conflicts with the buck input capacitor in the tested top-layer path. Neither the tested off-pad through-via escape nor the capacitor-only movement provides a verified route. The separate phase-B power trial has 43 connected nets and passes 46 of the 59 placement targets. It uses different component positions.

[Routing checks and remaining opens](routing-checks.json)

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
