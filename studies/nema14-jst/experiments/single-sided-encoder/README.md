# NEMA14 JST single-sided routing study

Run the native tscircuit development entry point from the study directory. It uses the same board components, placement and schematic as the default. Its copper includes the regulator-to-inductor route, the first driver charge-pump branch and the encoder wiring. The build verifies the input copper fingerprint and the digest of the complete emitted board.

~~~sh
bun experiments/single-sided-encoder/build.ts /tmp/nema14-jst-encoder.circuit.json
python mechanical/compact/check-single-sided.py /tmp/nema14-jst-encoder.circuit.json --positions mechanical/compact/single-sided-positions-review.csv
python scripts/inspect-copper.py /tmp/nema14-jst-encoder.circuit.json /tmp/nema14-jst-native.json --preserve-joins mechanical/compact/single-sided-connected.json
python mechanical/compact/check-cam-export.py /tmp/nema14-jst-encoder-plots --board /tmp/nema14-jst-encoder.circuit.json --require-clean-silkscreen --preserve-joins mechanical/compact/single-sided-connected.json
~~~

**Full release acceptance fails with 35 open nets.** Native and Gerber checks agree on 35 of 70 complete nets. Both report zero shorts, zero clearance violations and zero previously joined groups lost. The candidate has 261 traces and 135 vias. All plated via drills measure 0.30 mm in the drill file, every pad is at least 0.45 mm and all 540 layer rings passed. KiCad reports 99 unconnected items and 116 supplier footprint library warnings. The two existing USB signal segments retain adjacent ground over their full width. Full USB routing, impedance, the driver return process and assembly qualification remain open. [Native copper](native-copper.json) · [Gerber and drill measurements](cam-readback.json) · [Refilled KiCad DRC](kicad-drc.json)

The optional bottom AS5600 remains DNP. Its SDA and SCL pins have continuous copper to their matching RP2040, sensor and pull-up terminals. Both chip supply pins connect to the regulator output at L_BUCK.pin2, the 3.3 V test pad, flash VCC and the optional bulk encoder capacitor. The small encoder bypass C_ENCODER still belongs to a separate supply group. DIR and GND reach the same ground region. OUT and PGO retain their original unassigned state. The whole board still has 23 separate 3.3 V groups and 13 ground groups. No powered hardware test has been performed.

The bottom SCL escape uses two new 0.30 mm drills. Rerouting the two LED control lines made room for the SCL branch and a 1.270 mm supply-pin tie. The 0.30 mm bottom branches from DIR to ground and from the supply tie to existing 3.3 V copper measure 5.755 mm and 6.739 mm. The regulator-to-inductor bridge still measures 0.549985 mm at the narrowest plotted section.

The board retains all 106 component identities and 336 assigned terminals. The 96 fitted components are on top. The underside has the unpopulated encoder and seven exposed probe pads. Both encoder capacitors are DNP on top. The placement CSV matches all 96 fitted parts, and the stencil has 355 top apertures and zero bottom apertures. Placement and enclosure geometry are identical to the model that passed the 37 connector sweeps. Plug dimensions, rear motor threads and production tolerances still require physical verification.

Six 0.45 mm supply links join the inductor output group to the flash supply, encoder supply, the second output capacitor and other branches. Current capacity, transient performance, thermal rise and voltage drop still require verification. The exact board passes 46 of 59 electrical-placement distances and neither of the two driver return corridors. [Electrical placement](locality.json) · [Critical routes](critical-paths.json)

Circuit JSON SHA-256 `92093cddc2324ba8c574a7a63871a800057490c63e725778fccd58be4773f9e5`.
