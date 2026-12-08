# NEMA14 JST motor-current return trial

This optional build starts from the [compact board at f36a4ef](https://github.com/AnasSarkiz/NEMA14_RP2040/tree/f36a4ef09e1d28d2e95f467f5b716f205872d149/studies/nema14-jst). Both shunts keep their original rotation and position. The KiCad placement CSV matches the default board byte for byte. All 96 fitted components remain on top. The bottom holds the DNP encoder and seven exposed probes.

![Top shunt lands and inner-layer return paths](motor-returns.svg)

| Measurement | Default compact board | Four-via trial |
| --- | ---: | ---: |
| Complete terminal nets out of 70 | 38 | 40 |
| GND terminals in the main group out of 88 | 86 | 88 |
| KiCad unconnected items | 79 | 76 |
| Placement targets met out of 59 | 46 | 46 |
| Nominal 0.60 mm dedicated motor returns under 5 mm | 0 | 2 |
| Native / plotted shorted groups | 0 / 0 | 0 / 0 |
| Native / plotted copper-clearance violations | 0 / 0 | 0 / 0 |

The phase A and phase B return lengths are 4.565 mm and 4.218 mm. Each runs from pin 2 of its shunt through a 0.45 mm pad with a 0.30 mm drill, along a dedicated inner1 strip, and into the A4988 exposed pad through its own via. The outer via annuli sit 0.085 mm and 0.085 mm inside their respective shunt land edges at the closest point. The measured overlap of each strip with the ordinary ground plane outside the driver pad is zero. The shunt pin 1 distances to the corresponding driver sense pin are 3.771 mm and 3.906 mm against the 4 mm placement target. The SENSE1 and SENSE2 copper connections are still open. Both resistor orientations match the ordinary board.

The controller now drives the A4988 SLEEP pin through a continuous 0.20 mm connection. Three off-pad 0.45/0.30 mm vias link the top escapes to 17.284 mm on inner1 and 8.122 mm on bottom. All three SLEEP terminals, including R_SLEEP pin 1, are in one group in both native and plotted copper. Local inner2 detours retain PD_GOOD and DATA_CC2. The refilled KiCad check reports zero track, edge or copper-sliver violations. The bottom-layer signal adds no underside assembly. [Signal path measurements](sleep-route.json)

The trial retains complete BOOT_PAD and PD_CFG connections after rerouting local copper. Independently composed Gerbers and Excellon match all 156 plated vias and all 624 nominal rings across four signal layers. Each drill is 0.30 mm. The 0.45 mm pads have a 0.075 mm nominal radial annulus. Refilled KiCad also reports 116 supplier-footprint library warnings. The board has 30 incomplete nets and fails full electrical acceptance.

## Selective fill and assembly

Four via drill openings are exposed through the top mask. Neither surface has any additional exposed via drill. The two shunt drill disks lie entirely under the plotted top paste. The two driver-pad annuli clear the nearest paste apertures by 0.1073 and 0.1109 mm. Independent readback matched each auxiliary-layer marker to exactly one plated drill and zero nonplated drills. [Fill readback](overlay/fill-readback.json)

Draft manufacturing remark for review only. Selectively epoxy-fill and planar copper-cap the four holes marked on the auxiliary sk layer. Confirm the production stack, 0.075 mm annular-ring capability, cap flatness, stencil and assembly process for the two shunt pads before release. The auxiliary layer and routing data are engineering review artifacts. No fabrication or assembly process has been accepted.

## Reproduction

Run from the NEMA14 JST study directory with the dependencies used by the compact board. The trial builder verifies the baseline copper source hash and the byte hash of its native output. The complete-connectivity commands return a failure until all nets connect.

~~~sh
trial=experiments/shunt-placement-returns
bun "$trial/build.ts" /tmp/nema14-motor-ground.json
python mechanical/compact/check-single-sided.py /tmp/nema14-motor-ground.json --positions mechanical/compact/single-sided-positions-review.csv
python scripts/inspect-copper.py /tmp/nema14-motor-ground.json /tmp/nema14-native.json --preserve-joins mechanical/compact/single-sided-routed-groups.json
python scripts/measure-locality.py /tmp/nema14-motor-ground.json /tmp/nema14-locality.json
python scripts/check-critical-paths.py /tmp/nema14-motor-ground.json /tmp/nema14-critical.json "$trial/reservation.json" --routed
python mechanical/compact/check-cam-export.py /tmp/nema14-trial-plots --board /tmp/nema14-motor-ground.json --preserve-joins mechanical/compact/single-sided-routed-groups.json --measure-single-sided-power --require-clean-silkscreen
python "$trial/check-paths.py" /tmp/nema14-motor-ground.json /tmp/nema14-measured-returns.json
python "$trial/check-fill.py" /tmp/nema14-motor-ground.json /tmp/nema14-trial-plots /tmp/nema14-trial-fill
~~~
