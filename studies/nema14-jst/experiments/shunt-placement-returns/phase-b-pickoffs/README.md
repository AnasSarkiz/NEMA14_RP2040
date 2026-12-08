# NEMA14 JST phase-B shunt pickoffs

Both INA240 inputs reach their respective shunt lands in this optional five-fill development build. The driver and JST still need independent motor-current paths to those lands. Each shunt terminal has two copper islands. Completing the power paths will require rerunning the shunt-pad cut test to prove that winding current and measured voltage share copper only at the land.

| Signal | Verified connection | Top + inner2 length, excluding barrel height | Open power terminal |
| --- | --- | ---: | --- |
| B_DRV_PLUS | R_SHUNT_B pin 1 to U_IB IN_POS | 7.967 mm | U_DRV OUT2A |
| B_PLUS | R_SHUNT_B pin 2 to U_IB IN_NEG | 5.493 mm | J_MOTOR B_PLUS |

The four new through vias have 0.45 mm lands and 0.30 mm drills. All four drill openings are covered by mask on both surfaces. Two existing traces, TEMP_SDA and ENABLE_N, take local inner2 detours. This keeps inner1 free of additional signal tracks. The 0.20 mm pickoffs carry amplifier input current. The thin branches must be kept out of the winding-current path.

All 106 component identities, 336 assigned pins, schematic records, placements and mask/paste definitions match the parent trial. All 96 fitted parts are on top. The bottom has the AS5600 marked DNP and seven exposed test pads. The stencil has 355 top apertures and zero bottom apertures. The two top encoder capacitors are DNP. The prior enclosure sweep remains applicable to this unchanged placement and component geometry. Motor rear threads and actual kit cable bodies still need measurement.

Native copper and independently read Gerbers preserve every prior group of joined terminals, including the two rerouted signals. Both verify the two new joins. Neither detects a short or a clearance violation. All 164 drills and all 656 layer rings were read back. The same five selective-fill markers still match their drills. KiCad reports 72 unconnected items (previously 74) and 116 footprint library warnings. There are 42 complete nets out of 70. The 13 locality failures, open motor-current paths and incomplete critical-path tests remain. Selective fill, cap planarity, stackup, current capacity and stencil performance still require process qualification.

From the study directory, build both boards and run the checks below. The parent README includes the single-sided assembly and return-path checks. The retained terminal groups are applied independently to native and manufacturing-format copper.

~~~sh
trial=experiments/shunt-placement-returns
pickoffs="$trial/phase-b-pickoffs"
bun "$trial/build.ts" /tmp/nema14-parent.json
bun "$trial/build.ts" /tmp/nema14-pickoffs.json --phase-b-pickoffs
python mechanical/compact/check-single-sided.py /tmp/nema14-pickoffs.json --positions mechanical/compact/single-sided-positions-review.csv
python scripts/inspect-copper.py /tmp/nema14-pickoffs.json /tmp/nema14-native.json --preserve-joins "$pickoffs/preserved-groups.json" --development-clearance
python mechanical/compact/check-cam-export.py /tmp/nema14-pickoff-plots --board /tmp/nema14-pickoffs.json --preserve-joins "$pickoffs/preserved-groups.json" --report-only --require-clean-silkscreen --measure-single-sided-power
python "$trial/check-fill.py" /tmp/nema14-pickoffs.json /tmp/nema14-pickoff-plots /tmp/nema14-pickoff-fill
python "$pickoffs/check.py" /tmp/nema14-parent.json /tmp/nema14-pickoffs.json /tmp/nema14-native.json /tmp/nema14-pickoff-plots/cam-readback.json /tmp/nema14-pickoff-drc.json /tmp/nema14-pickoff-measurements.json
~~~

The final command expects a freshly refilled KiCad JSON DRC report at the indicated path. The retained reports are [native copper](native-copper.json), [Gerber readback](cam-readback.json), [KiCad DRC](kicad-drc.json), [critical paths](critical-paths.json) and [pickoff measurements](measurements.json).
