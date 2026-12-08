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

The ordinary build below produces the checked 31.4 mm board. Native copper and independently reconstructed Gerbers agree on 38 of 70 complete nets, with zero shorts, zero copper-clearance violations and all assigned endpoints present. The refilled KiCad board has 79 unconnected items and 116 supplier-footprint library warnings. All 145 vias have a 0.30 mm drill. There are 56 pads of 0.45 mm and 89 of 0.60 mm. Readback found all 145 drills and all 580 annular rings. The 0.075 mm minimum nominal annulus still needs fabrication-process acceptance. [Native copper](single-sided-checks/native-copper.json) · [Gerber and drill readback](single-sided-checks/cam-readback.json) · [Refilled KiCad DRC](single-sided-checks/kicad-drc.json)

Two top-side traces join the RP2040 regulator output to DVDD50 and its local bypass capacitor. The first is 2.420 mm long at 0.24 mm nominal width, and the second is 2.341 mm at 0.18 mm. The narrowest plotted widths between pad centres are 0.200000 and 0.175906 mm. Four separate 1.1 V terminal groups remain. The buck switch-to-inductor connection measures 0.549985 mm at its narrowest plotted section.

A 0.50 mm top branch links the power-delivery configuration resistor to the motor-voltage divider input on PD_VBUS. Three new 0.30 mm branches join the MCU and USB bypass capacitors, IOVDD1 and the power-LED resistor to existing 3.3 V copper. KiCad’s open count fell by four. Eleven PD_VBUS groups remain.

Both A4988 charge-pump pins connect to the two lands of C_CP. The two 0.20 mm paths total 2.527 mm for CP1 and 2.262 mm for CP2 in the board plane, excluding barrel height. CP1 crosses inner2 and CP2 crosses the bottom. Each leg uses two off-pad 0.45 mm pads with 0.30 mm through drills. The capacitor and driver keep their positions. The stencil on the bottom remains empty. Full switch-loop behavior and the separate VCP bypass connection remain open.

Both bottom encoder I²C pins have continuous copper to the controller, pull-ups and temperature sensor. Both supply pins reach the inductor output, flash and 3.3 V probe in the same 20-terminal group. DIR and GND reach the same 86-terminal ground group. The complete board still has 20 separate 3.3 V groups and three ground groups. The optional encoder and both optional capacitors remain DNP.

Three additional top-side connections join the crystal load capacitor C_XIN, red-status transistor Q_STATUS_R and buzzer transistor Q_BUZZER to the main ground group. Their trace lengths are 1.572, 2.079 and 1.895 mm respectively. All three use existing copper without new vias. The shunt returns remain unresolved.

The driver exposed pad now shares continuous top copper with GND, GND18, ROSC and the ground side of its logic bypass capacitor. That capacitor joins the main 86-terminal ground group. The two dedicated 0.60 mm motor-current returns still require separate routing. On LOGIC_IN, a 2.156 mm top trace connects the buck VIN pin to its input capacitor. Its nominal width is 0.30 mm, and the narrowest plotted connection between land centres is 0.300 mm. Three LOGIC_IN terminal groups remain. The USB power-configuration resistor now connects to the main ground group through 1.925 mm of 0.20 mm top copper to C_VM_SENSE pin 2, without adding a via. [Measured copper widths](single-sided-checks/cam-readback.json)

R_CC2 pin 2 and R_STATUS_PD_G pin 2 now reach the main ground group through 3.568 mm and 0.854 mm of 0.20 mm top copper respectively. Each uses an off-pad 0.60 mm via with a 0.30 mm drill. Local detours preserve the original STATUS_G_C endpoints on top and BUZZER_SINK endpoints on inner2. Of the 88 ground terminals, 86 now share the main group. The remaining two are the motor-driver shunt return pads.

The board meets 46 of 59 placement targets. Both motor-driver sense-return corridors, full USB data routing and reference, remaining power routing, stackup, impedance and top-side assembly qualification remain open. Both RP2040 USB pins now connect to pin 1 of their respective series resistors. R_DM rotated 180° about its existing top-side centre. D+ uses 0.766 mm of 0.20 mm top copper and D− uses 0.612 mm, both without vias. Drilled Gerber readback found continuous inner1 ground under all five routed USB line segments. Both receptacle-to-resistor data nets remain open and differential impedance is unqualified. [Electrical placement](single-sided-checks/locality.json) · [Critical paths](single-sided-checks/critical-paths.json)

Run these commands from the study directory. The two full electrical acceptance commands return a failure while the board has open nets.

~~~sh
bun mechanical/compact/build-single-sided.ts /tmp/nema14-jst.circuit.json
python mechanical/compact/check-single-sided.py /tmp/nema14-jst.circuit.json --positions mechanical/compact/single-sided-positions-review.csv
python scripts/inspect-copper.py /tmp/nema14-jst.circuit.json /tmp/nema14-jst-copper.json --preserve-joins mechanical/compact/single-sided-routed-groups.json
python mechanical/compact/check-cam-export.py /tmp/nema14-jst-plots --board /tmp/nema14-jst.circuit.json --measure-single-sided-power --require-clean-silkscreen --preserve-joins mechanical/compact/single-sided-routed-groups.json
~~~

The earlier two-sided routed checkpoint has its own explicit build switch. Its routing reports and dev.12 preview apply to that checkpoint. The hosted electrical release job also requires complete connectivity on the freshly generated single-sided board.

The [optional motor routing study](../../experiments/shunt-placement-returns/README.md) retains the same 96 top-side placements. Its four-fill configuration connects SENSE2 and completes 41 of 70 nets. A fifth selectively filled and planar-capped hole at the driver lead also connects SENSE1 and completes 42. The fabrication and electrical release gates remain open.
