# NEMA14 JST phase-A current return and regulator escape

The reviewed board remains the [single-sided control](../mcu-output-routing/). Both trials are development evidence. The PCB has a 31.4 mm outline inside the 35 mm enclosure. All 96 fitted parts remain on top, with the optional DNP encoder and seven test pads on the underside. The motor mounting model still assumes a rear fixture. The supplier drawing verifies the four threaded positions on the shaft face.

| Same checks on each built board | Control | One transistor moved | Transistor and pull-down moved |
| --- | ---: | ---: | ---: |
| Complete terminal nets out of 70, native and plotted | 54 | 54 | 53 |
| Refilled KiCad unconnected items | 36 | 35 | 37 |
| Plotted ground islands containing terminals | 4 | 3 | 4 |
| Native shorts / nominal clearance violations | 0 / 0 | 0 / 0 | 0 / 0 |
| Plotted shorted net groups / named copper clearance failures | 0 / 0 | 0 / 0 | 0 / 0 |
| KiCad dangling vias, in addition to 116 footprint-library notices | 0 | 1 | 2 |
| Through vias, all 0.30 mm holes and minimum 0.45 mm lands | 212 | 214 | 214 |

## What blocked the motor return

At the original position, the red status transistor blocks escape from R_SA.pin2. Moving it freed two ordinary ground via sites. Two 0.60 mm top branches feed these vias, spaced 0.629 mm on centre. A third 1.774 mm branch also reaches an existing ground barrel. The plotted inner1 plane reaches the driver exposed-pad ground barrel. The one-component trial preserves connectivity among the original 50 ground barrels at each of the six screened plane widths, up to 1.0 mm. These are geometric measurements. Current capacity, voltage drop and temperature require a chosen stack and verification.

With Q_STATUS_R at (3.225, 15.075) mm, rotated 90°, the C154728 supplier mesh penetrates the lid’s USB support rib by 0.185825 mm³. Of 757 model vertices, 362 sit at least 0.005 mm inside the lid. The connector sweeps pass even with this collision. Both static component clearance and moving connector clearance are necessary.

At (4.500, 14.025) mm, rotated 0°, the transistor clears the rib. The buzzer pull-down moves to (−6.475, −2.500) mm, rotated 270°. Both fitted bounds clear the tray, lid, receiver, sleeves, screws and seated plug models. All 37 modeled connector and tool motions clear. The closest fitted-body pair across all 4,560 pairs measures 0.522 mm. The minimum involving either moved part is 0.550 mm. Physical fit and harness tolerances remain first-article checks.

Copper readback still separates R_BUZZER_PD.pin1 from Q_BUZZER.pin1 and R_BUZZER_GATE.pin2, and Q_STATUS_R.pin3 from the main ground. The solver and local repairs restored the indicator control and output and the enable pull-up. The 59 placement-locality checks pass. Both trials reproduce the existing coarse overlap warnings for R_SHUNT_A/C_IADC_B and C_TEMP/D_PWR. The fitted-body check used the 3D envelopes. Neither trial qualifies for promotion.

## Coordinated routing and specific power escape

Capacity Autorouter 0.0.1169 received the USB data paths, motor outputs, shunt connections, RP2040 supply and reopened low-current connections together. The first request passed 18 connections and 409 fixed routes. It stopped after 4.60 seconds, peaking at 564,420 KiB. The enclosure-clearing request passed 20 connections and 407 fixed routes. It stopped after 5.27 seconds, peaking at 562,740 KiB. Both stopped in portPointPathingSolver on the 1.1 V regulator output group and emitted no solved route. The source bundles preserve the separately constructed copper repairs.

The enclosure-clearing run identifies C_VREG_OUT.pin1 and U_MCU.VREG_OUT by their actual board ports. The 2.888 mm direct top centreline intersects two fixed MCU lands carrying 3.3 V, VREG_IN and ADC_AVDD, followed by other copper in the required clearance envelope. A straight 0.25 mm connection cannot work here. The next layout trial needs an outward escape from VREG_OUT and a reachable capacitor location with a short ground return. Removing the two nearby signal tracks alone did not solve the coordinated request. [Measured direct-path crossings](regulator-direct-crossings.json).

## Reproduction and review

Each router ZIP includes the exact SRJ input, removed fixed tracks, lockfile, runner, timing and failure. In an isolated directory install the lockfile dependencies with `npm ci`, then run `bun route.ts input.srj.json router 100 2`. Each source ZIP includes positions, replayable copper and the resulting Circuit JSON. To reproduce from TypeScript, put positions.json and copper.json beside a copy of [the shared build script](../guarded-winding-routing/build.ts) in a sibling directory under experiments, and run it with the output board path. Each checks ZIP includes native, locality, critical-path, refilled KiCad and CAM readbacks, plots, drills and mechanical results. Board and archive hashes are in the [comparison](comparison.json). These trial plots are for review and retain open circuits.
