# NEMA14 JST phase-B motor connector

The motor JST B+ contact, R_SHUNT_B pin 2 and the INA240 negative input now share one connected net. A native geometry test removed the actual top shunt land. That broke the connection between the amplifier and the motor contact, demonstrating a separate voltage pickup at the resistor. This verifies one side of a two-terminal shunt. On the other side, R_SHUNT_B pin 1 connects to the amplifier positive input. U_DRV OUT2A still needs its motor-current path to that land.

| New winding-path segment | Layer | Width | Trace length |
| --- | --- | ---: | ---: |
| Shunt escape | Top | 0.45 mm | 2.090 mm |
| Shunt via to first transition | Inner2 | 0.45 mm | 5.998 mm |
| Between transitions | Bottom | 0.45 mm | 19.702 mm |
| Second transition to the motor connector via | Inner2 | 0.45 mm | 19.377 mm |
| Motor JST escape | Top | 0.45 mm | 5.534 mm |

The previous B+ trial used 31.379 mm of inner1 copper against the 8 mm total motor-phase limit. It also exceeded the 30 mm single-section limit. The replacement uses zero motor-phase trace length on inner1. B+ measures 52.700 mm of 0.45 mm trace excluding its four through barrels. The 0.20 mm amplifier branches carry input current. The longer power path still needs a stack-specific current, voltage-drop and temperature check. [Original rule failure](previous-layer-policy.json) · [Replacement layer checks](layer-policy.json)

RUN and DATA_CC1 now use 18.944 mm and 18.159 mm inner1 sections, and TEMP_SCL is rerouted on bottom. A separate 3.681 mm long, 0.45 mm wide inner2 ground link reconnects the ground island containing the MCU exposed pad. All 88 assigned ground terminals share one net, including the MCU, its test-enable pin, the encoder direction pin and the buzzer transistor. The largest native inner1 ground region measures 769.962 mm² against the 700 mm² minimum. The existing modeled USB reference remains continuous along all five checked segments. Impedance and motor noise remain unmeasured.

Native and independently reconstructed manufacturing copper agree on **43 of 70 complete nets**, with zero shorts and zero copper clearance violations at the 0.15 mm rule. KiCad reports 71 unconnected items and 116 library warnings after refill. All 168 plated via drills measure 0.30 mm nominal with lands of at least 0.45 mm. The readback finds all 168 drills and 672 layer rings. All four new B+ drill openings are tented on both surfaces. The same five previously identified holes remain marked for selective fill and planar cap.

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
python "$trial/phase-b-power/check-layers.py" /tmp/nema14-motor-plus.json /tmp/nema14-plus-layer-policy.json
python "$trial/phase-b-power/check.py" /tmp/nema14-pickoffs.json /tmp/nema14-motor-plus.json /tmp/nema14-plus-native.json /tmp/nema14-plus-plots /tmp/nema14-plus-drc.json /tmp/nema14-plus-critical.json /tmp/nema14-plus-measurements.json
~~~

The complete critical-path check returns a failure while motor and bypass paths remain open. The focused checker reads the generated report and the exact refilled KiCad JSON report. [Route measurements](measurements.json) · [Native copper](native-copper.json) · [Gerber and drill readback](cam-readback.json) · [KiCad DRC](kicad-drc.json) · [Shunt-pad cut test](critical-paths.json) · [Selective fill readback](fill-readback.json)
