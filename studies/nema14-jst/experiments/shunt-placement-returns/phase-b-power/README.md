# NEMA14 JST phase-B motor connector

The motor JST B+ contact, R_SHUNT_B pin 2 and the INA240 negative input now share one connected net. A native geometry test removed the actual top shunt land. That broke the connection between the amplifier and the motor contact, demonstrating a separate voltage pickup at the resistor. This verifies one side of a two-terminal shunt. On the other side, R_SHUNT_B pin 1 connects to the amplifier positive input. U_DRV OUT2A still needs its motor-current path to that land.

| New winding-path segment | Layer | Width | Trace length |
| --- | --- | ---: | ---: |
| Shunt escape | Top | 0.45 mm | 2.090 mm |
| Motor JST escape | Top | 0.45 mm | 7.981 mm |
| Between the two through vias | Inner1 | 0.60 mm | 31.379 mm |

The new power path measures 41.450 mm excluding barrel height. The 0.20 mm amplifier traces carry input current. The revised plane preserves all previous joined pins and the modeled ground reference under all five USB segments. Its longer motor path still needs a stack-specific current, voltage-drop and temperature check. Impedance and motor noise remain unmeasured.

Native and independently reconstructed manufacturing copper agree on **43 of 70 complete nets**, with zero shorts and zero copper clearance violations at the 0.15 mm rule. KiCad reports 71 unconnected items and 116 library warnings after refill. All 166 plated via drills measure 0.30 mm nominal and their lands are at least 0.45 mm. The Gerber readback finds every drill and all 664 layer rings. Both new drill openings are tented on both surfaces, and the same five holes remain marked for selective fill and planar cap.

All 96 fitted components are on top. The bottom has the AS5600 marked DNP and seven bare test pads. Native and plotted solder paste totals are 355 top and zero bottom. The inventory, pin mapping, part placement, connector envelopes and motor assembly geometry are identical to the parent pickoff build. The earlier 37 motion sweeps apply to the same modeled parts. Real plug fit and the motor rear threads are unverified. The 27 open nets, 13 failing locality targets and fabrication process qualification still prevent release.

## Reproduction

From the study directory, build the parent and power configurations. Use the same KiCad export, refill and complete native/CAM commands as for the parent, with its retained terminal group file. The native named-trace audit has no separate trace IDs for the positive and negative shunt branches. The independent pad-cut test identifies connectivity from physical copper geometry.

~~~sh
trial=experiments/shunt-placement-returns
bun "$trial/build.ts" /tmp/nema14-pickoffs.json --phase-b-pickoffs
bun "$trial/build.ts" /tmp/nema14-motor-plus.json --phase-b-power
python mechanical/compact/check-single-sided.py /tmp/nema14-motor-plus.json --positions mechanical/compact/single-sided-positions-review.csv
python scripts/inspect-copper.py /tmp/nema14-motor-plus.json /tmp/nema14-plus-native.json --preserve-joins "$trial/phase-b-pickoffs/preserved-groups.json" --development-clearance
python mechanical/compact/check-cam-export.py /tmp/nema14-plus-plots --board /tmp/nema14-motor-plus.json --preserve-joins "$trial/phase-b-pickoffs/preserved-groups.json" --report-only --require-clean-silkscreen --measure-single-sided-power
python scripts/check-critical-paths.py /tmp/nema14-motor-plus.json /tmp/nema14-plus-critical.json "$trial/reservation.json" --routed
python "$trial/check-fill.py" /tmp/nema14-motor-plus.json /tmp/nema14-plus-plots /tmp/nema14-plus-fill
python "$trial/phase-b-power/check.py" /tmp/nema14-pickoffs.json /tmp/nema14-motor-plus.json /tmp/nema14-plus-native.json /tmp/nema14-plus-plots /tmp/nema14-plus-drc.json /tmp/nema14-plus-critical.json /tmp/nema14-plus-measurements.json
~~~

The complete critical-path check returns a failure while motor and bypass paths remain open. The focused checker reads the generated report and the exact refilled KiCad JSON report. [Route measurements](measurements.json) · [Native copper](native-copper.json) · [Gerber and drill readback](cam-readback.json) · [KiCad DRC](kicad-drc.json) · [Shunt-pad cut test](critical-paths.json) · [Selective fill readback](fill-readback.json)
