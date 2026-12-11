# NEMA14 JST routing trials

## DIR breakout on the NEMA14 JST compact board

The opt-in `dir-breakout` trial moves the 3.3 V and ENABLE_N barrels beside the RP2040 to give GPIO7 a 0.45 mm land and 0.30 mm through drill. I_B_RAW remains on bottom copper through the revised area. All fitted components retain their original positions. Rebuild from the study directory with the following command.

```sh
python experiments/compact-routing-checkpoint/trials/replay.py dir-breakout /tmp/nema14-jst-dir-breakout.json
```

The two first-inner DIR tracks extend 12.4 mm from the MCU end and 1.8 mm from the motor-driver end. KiCad 10.0.8 reports both tips as dangling. Native and plotted copper still separate the two DIR terminal groups. USB_DM and VREF also remain open. The 67 connected nets retain all previous ground witness pairs at tested widths from 0 to 1.00 mm. The Gerber readback checks all 269 through vias on four layers.

Both overlap messages come from MatchPack's initial schematic-layout pass. A diagnostic replay captured the call through `applySchematicMatchPackLayoutToTree` and reproduced the identical Circuit JSON. The delivered schematic has 106 symbols on seven sheets with zero positive-area box intersections.

The current PCB has 96 fitted packages and 4,560 body pairs. Every pair has disjoint nominal supplier-model bounds and disjoint courtyard interiors. The closest body bounds are BZ1 and R_USB_SENSE_H at 0.522074 mm. The pairs named by MatchPack have body gaps of 11.298666 mm (R_SHUNT_A/C_IADC_B) and 15.902194 mm (C_TEMP/D_PWR). These are CAD dimensions before assembly tolerance.

Run `python experiments/compact-routing-checkpoint/trials/check-native-bodies.py BOARD.json` on a fresh replay to screen fitted bodies and top courtyards. CI uses the local bounds of the 43 distinct supplier OBJ files at the positions, origins and rotations emitted by the PCB. Add `--verify-models` to compare the supplier bytes and vertex extrema with the reviewed hashes and bounds.

Two isolated, complete DIR routes passed native copper clearance and reduced KiCad's unconnected items to two. The more direct route retained only 1,131 of 1,378 first-inner witness pairs at 0.45 mm, 706 of 946 at 0.60 mm and 130 of 329 at 1.00 mm. The alternate retained 1,275, 861 and 172 respectively and also lost 53 pairs at 0.30 mm. Neither complete route is included here. The ground-width and electrical release checks remain active.

The route deltas replay from the 264-via conditional-fill control at commit `3f1fd520`. They are opt-in. Native and Gerber terminal-group checks retain the control’s named joins. KiCad refill and measured ground widths also gate adoption.

| Generation | Connected nets | Changed terminal groups | KiCad unconnected items after refill | Native shorts / clearance findings | Plotted shorts / clearance findings | Through vias |
| --- | ---: | --- | ---: | --- | --- | ---: |
| Control | 64/70 | USB_DP has 3, V3V3 has 5 | 10 | 0 / 0 | 0 / 0 | 264 |
| USB D+ trial | 64/70 | USB_DP has 2 | 9 | 0 / 0 | 0 / 0 | 264 |
| USB D+ with STEP rerouted | 64/70 | USB_DP has 2 | 9 | 0 / 0 | 0 / 0 | 262 |
| Flash-bus trial | 65/70 | QSPI_SD0 joined, USB_DP has 2 | 9, including a new GND finding | 0 / 0 | 0 / 0 | 265 |
| Flash return trial | 65/70 | QSPI_SD0 joined, USB_DP has 2 | 8 | 0 / 0 | 0 / 0 | 264 |
| MCU I/O supply at pin 10 | 66/70 | V3V3 has 3 islands | 5 | 0 / 0 | 0 / 0 | 265 |
| USB D+ through the protector | 66/70 | USB_DP joined, V3V3 has 4 islands | 6 | 0 / 0 | 0 / 0 | 264 |
| Local driver bypass | 65/70 | V3V3 has 4 islands | 7 | 0 / 0 | 0 / 0 | 264 |
| Flash and buzzer on bottom | 65/70 | QSPI_SD0 joined, USB_DP has 2 | 8 | 0 / 0 | 0 / 0 | 264 |
| Direction on first inner layer (rejected) | 66/70 | DIR joined | 7 | 0 / 0 | 0 / 0 | 265 |
| Driver bypass trial | 64/70 | V3V3 has 4 | 9 | 0 / 0 | 0 / 0 | 265 |

### USB protector power feed

The opt-in `usb-esd-feed` trial moves the protector's DATA_VBUS via from (12.255, 6.030) to (11.925, 6.150) mm. A 0.45 mm top trace feeds the same VBUS pad. A 0.45 mm bottom branch joins the original junction. The drill is 0.30 mm and the land is 0.45 mm. The trial restores first-inner ground at the old barrel and clears the new barrel. The prior `usb-supply-bank` board remains available as the control.

The measured D− centreline from U_ESD.DM1 to R_DM.pin2 is 6.526 mm long and 0.20 mm wide. On identical Gerber settings, its area outside connected first-inner ground falls from 0.13605 mm² on the control to zero on the trial. The proposed centreline occupies 0.26497 mm² of existing D+ copper and is excluded from the PCB copper. D+ still passes its protector flow-through test. Simultaneous pair routing and stack-specific impedance remain open.

Native and plotted copper preserve all 67 previously joined nets, all 267 via drills and their lands, and all six ground-return width checks. Existing D+ and D− segments retain 20/20 ground coverage. KiCad 10.0.8 independently refills the control and trial with three open connections, zero copper errors, one dangling-via warning and 116 footprint-library warnings. The three remaining opens are D−, DIR and VREF. Both boards retain the original placement and single-sided assembly.

Run the following from the study directory. The native board rebuilds at SHA-256 `85fb12fdd5599b5b4548c51a05faf7fa8bee81ac3d210cdff840e0d4dfc79e22`.

```sh
trial=experiments/compact-routing-checkpoint
python "$trial/trials/replay.py" usb-esd-feed /tmp/nema14-jst-esd-feed.json
python mechanical/compact/check-cam-export.py /tmp/nema14-jst-esd-plots \
  --board /tmp/nema14-jst-esd-feed.json --measure-single-sided-power \
  --preserve-joins "$trial/conditional-groups.json" --report-only
python "$trial/trials/measure-usb-corridor.py" /tmp/nema14-jst-esd-feed.json \
  /tmp/nema14-jst-esd-plots "$trial/trials/usb-esd-corridor.json" --require-coverage
```


### MCU supply and USB power breakout

The `usb-supply-bank` trial connects every 3.3 V terminal, including RP2040 IOVDD1 and C_IO1. Native TSX and fresh four-layer Gerbers agree on 67 of 70 nets with zero copper shorts or clearance violations. KiCad 10.0.8 reports three open connections after refill. They are USB_DM, DIR and VREF. [Top copper](usb-supply-bank-top.svg) · [Assembled motor and board](usb-supply-bank-assembly.png)

The original capacitor stays in place. A 0.25 mm supply trace reaches its MCU pin and a 0.45/0.30 mm through via at (8.445, 7.290) mm. A first-inner-layer trace joins the live supply. The data connector’s VBUS feed moves to a barrel at (11.775, 14.500) mm, and CC2 uses a new barrel at (8.950, 9.800) mm. The neighboring temperature-clock path moves on bottom. The two replaced 0.45 mm VBUS sections total 15.47 mm, up from 5.20 mm. The changed clock section shortens from 23.81 to 16.57 mm. Current and voltage-drop qualification for the selected stack remains open.

All 267 through vias match the 0.30 mm plotted drills and have at least 0.45 mm lands on all four layers. The six existing top mask exposures still require process acceptance. The 55 ground-via witnesses retain every earlier connection at all six widths through 1.00 mm. All 20 existing USB data segments have filled ground beneath them. The unfinished differential pair still requires stack-specific impedance verification.

The schematic, fitted components, their positions and enclosure are unchanged. All 59 locality checks pass. The assembled case clears all 37 modeled connector and tool motions. The two shunt placement targets, real harness fit and motor rear interface remain open. This is a development routing checkpoint.

Rebuild from the study directory with `python experiments/compact-routing-checkpoint/trials/replay.py usb-supply-bank /tmp/nema14-jst-usb-supply-bank.json`.

**The `mcu-io-supply` trial connects RP2040 IOVDD10 to the live 3.3 V rail.** [Top copper SVG](mcu-io-supply-top.svg) · [Motor and board assembly](mcu-io-supply-assembly.png) · [Native route delta](mcu-io-supply.json)

A 0.25 mm supply track reaches a 0.45 mm land with a 0.30 mm through drill at (4.550, 6.000) mm. A short inner2 connection joins existing 3.3 V copper. DATA_PRESENT now traverses inner1 between its original electrical islands. The first trial reduced KiCad unconnected items from six to five, but lost 282 original ground witness pairs at 0.45 mm and 228 at 0.60 mm. Restoring 0.55034 mm² of available ground in one region between X −7.448 and −6.061 mm, Y 3.848 and 5.908 mm, recovers every pair at all six measured widths. The hosted ground test reads the freshly plotted foils and compares each original pair of plated barrels. The new 265th drill retains the required land on all four foils.

Native copper and Gerber readback agree on 66 of 70 connected nets, zero shorts and zero clearance violations. The three 3.3 V islands consist of the live rail, MCU IOVDD1, and C_IO1.pin1. USB_DM, DIR and VREF also remain open. The existing copper still passes the D+ protector flow-through test and all 20 USB segments retain full-width ground coverage. The 96 fitted parts keep their top-side positions. The supply via is 0.294 mm from the earlier rejected DIR via location, which is too close to combine the two routes. DIR needs a different escape. USB impedance, two shunt placement corridors, fabrication-process acceptance and physical motor fit remain open. Replay from the study directory with `python experiments/compact-routing-checkpoint/trials/replay.py mcu-io-supply /tmp/nema14-jst-mcu-io-supply.json`.

**The `usb-flow` development checkpoint connects both receptacle D+ pads to the series resistor through opposite pads of the USB protector.** [Top copper SVG](usb-flow-top.svg) · [3D motor and PCB](usb-flow-assembly.png) · [Routing delta](usb-flow.json)

The connector’s D+ and D− jumpers pass on opposite sides of the contact row. The DATA_CC1 via moves from (11.115, 9.795) to (9.022, 10.594) mm with its original 0.60 mm land and 0.30 mm drill. Two MCU bypass grounds retain their top traces to a shared barrel now at (9.562, 5.815) mm. D+ enters U_ESD.DP2, crosses the original 0.20 mm bridge and exits U_ESD.DP1 to R_DP.pin2. The review test cuts the centre of that bridge in a copy of the plotted top copper. This separates the two connector contacts and DP2 from DP1 and the resistor. An earlier 66-net geometry failed this test because the incoming trace contacted both protector pads.

The native board rebuilds at SHA-256 `f3fc70581e5ff4fdb3de2c976f1e658b2ad2c1ff4d91d5b09fdf43be0a84442a`. Native and Gerber readback agree on 66 of 70 nets with zero shorts or measured clearance errors. KiCad 10.0.8 refill reports six unconnected items, 116 footprint-library warnings and one dangling DIR via. All 264 barrels have 0.30 mm holes and at least 0.45 mm lands on every layer. Each of the six original ground-width tests retains every witness pair. All 20 routed USB segments have full-width ground underneath. The D− path from U_ESD to R_DM is still open. The 1.700 mm copper-edge gap between the protector bridges and the unfinished pair require a stack-specific signal-integrity review. DIR, V3V3 and VREF also remain open. Both shunt placement-corridor checks still fail.

The native placement keeps all 96 fitted parts on top, with the DNP encoder and seven test points on the bottom. All 59 locality screens pass. On the rebuilt assembly all 37 connector and tool sweeps are clear. Actual rear mounting, harness handling, and fabrication process acceptance remain open. Rebuild with `python experiments/compact-routing-checkpoint/trials/replay.py usb-flow /tmp/nema14-jst-usb-flow.json` from the study directory. The prior 65-net boards remain replayable.

**The `driver-local-bypass` candidate connects the A4988 logic bypass while preserving the ground return.** Native and plotted copper now join C_DRV_LOGIC to driver VDD and ground on top. The 3.3 V rail has four terminal islands, down from five in `flash-bottom`. Pad-centre distance to VDD decreased from 2.805 to 1.616 mm. The 0.25 mm supply and 0.30 mm ground traces run on top without a new barrel. The voltage-monitor resistor keeps both its original electrical connections. The driver, charge-pump capacitor and phase-B sense resistor moved together by 0.055 mm. C_VCP’s supplier outline is on the assembly drawing. All 59 placement targets pass. [PCB top SVG](driver-local-bypass-top.svg) · [Motor and board assembly](driver-local-bypass-assembly.png)

The replay rebuilds board SHA-256 `7911b3d6303ba2abce6d5500904d6b43a24aa457d8ded68033b75e0d01b901b8`. Independent native and plotted copper agree on 65/70 nets with zero shorts, clearance findings or lost terminal groups. All 264 through-vias have 0.30 mm drills and at least 0.45 mm lands on all four layers. All original ground-witness pairs remain connected at all six tested widths. KiCad 10.0.8 refill reports seven unconnected items, a dangling DIR via and 116 footprint-library warnings. The 96 fitted parts remain on top with seven test pads and the DNP encoder on the bottom. The closest of 4,560 fitted-body bounding-box pairs measures 0.522 mm. On the rebuilt motor assembly all 37 closed-lid connector and tool sweeps have zero intersection volume, and the oversize negative control intersects by 36.005 mm³. All 106 source components, 374 source port records, 356 logical traces and 70 named nets match the previous checkpoint exactly. The five open nets are DIR, USB_DM, USB_DP, V3V3 and VREF. USB impedance, both shunt placement corridors, fabrication-process acceptance and physical motor fit remain open.

Replay this candidate with `python experiments/compact-routing-checkpoint/trials/replay.py driver-local-bypass /tmp/nema14-jst-local-bypass.json` from the study directory. The `flash-bottom` control remains available for electrical comparisons.

**The `flash-bottom` control connects the flash data pin and preserves all earlier ground paths.** The native source rebuilds byte-for-byte at SHA-256 `6db62c5faa86a19f23cc66552a5b5e0de9c9e2dce5416d0d5c82e9ff2483be2e`. The original 64-net control remains replayable. Flash QSPI_SD0 and BUZZER_SINK now run past each other on bottom copper. The buzzer retains its endpoints and uses no new via. The first inner foil needs only the two flash via antipads. Every original pair of ground barrels survives on that foil at each tested width, including 946/946 at 0.60 mm and 329/329 at 1.00 mm. Fresh KiCad 10.0.8 refill leaves eight unconnected items, one dangling DIR via and 116 footprint library warnings.

The independent Gerber/drill readback finds all 264 through vias have 0.30 mm drills and minimum 0.45 mm nominal lands on every layer. It finds 65 connected nets, no lost named joins, no shorts or clearance findings and no missing pins. Five nets still have multiple terminal groups: DIR, VREF, USB_DM and USB_DP each have two; V3V3 has five. All 17 presently routed USB segments have full-width ground coverage. USB pair completion and stack-specific impedance remain open. All 59 locality targets pass. Both shunt paths and Kelvin pickups retain continuity; both shunt placement corridor screens still fail.

Only trace and pour records differ from the flash return trial. The 96 fitted bodies, bottom DNP encoder and seven test points, enclosure, harness and four fasteners keep the same measured geometry. All 37 closed-lid CAD motion tests had zero intersection volume in that geometry. The separate fitted-body test measured all 4,560 pairs with a 0.522 mm minimum bounding-box gap; the preliminary schematic layout still issues two overlap warnings. Motor rear attachment, lead handling, stencil and fill process need qualification.

**The `direction-plane` trial closes DIR and fails the ground-return check.** It starts from `flash-bottom`, moves the local 3.3 V trace, and takes the USB power-sense trace and DIR through the first inner layer. A new 0.45/0.30 mm via at (4.504189, 6.289908) mm joins the MCU pad to DIR. Native and independently plotted copper show 66/70 nets, zero shorts or clearance errors, and no missing terminals or lost named joins. All 265 drills and their four-layer lands pass. KiCad 10.0.8 refill shows seven unconnected items, zero copper errors and 116 footprint library warnings. USB_DM, USB_DP, V3V3 and VREF remain open. The prior dangling DIR via now connects.

The trial’s Gerbers retain all original ground-barrel pairs through a 0.30 mm test width. They retain only 879/1,378 pairs at 0.45 mm, 546/946 at 0.60 mm and 196/329 at 1.00 mm. A geometry screen with full ground refill fits the new MCU via and power-sense route together while preserving every original pair. Adding DIR still loses 133 pairs at 1.00 mm. On that filled geometry the 1.6 mm portion of DIR centered near (11.032, −6.319) mm is sufficient by itself to lose those 133 pairs. An alternate multilayer route crossed two USB CC lines, the buzzer return, and a power LED trace. Local same-layer repairs at those four crossings did not close. Keep the 65-net board as the working checkpoint.

The 1.27 mm D+ trace joins U_ESD.DP2 to R_DP.pin2 on top. The corresponding D− escape and the complete pair still need routing and a stack-specific impedance check.

The combined USB and STEP trial removes two through vias at (11.880, 7.560) and (9.360, 14.184) mm in native coordinates. It joins the original STEP endpoints on the second inner layer. Total STEP centreline falls from 78.314 mm to 75.776 mm. One removed via intersected the alternative USB protector position. The current layout still uses its original protector position. All 262 plotted drills match 0.30 mm holes with complete nominal copper lands on all four layers. All previous ground witness pairs survive at six widths. All 17 existing USB segments project onto ground. The electrical release remains open for the unfinished pair, impedance and the other open nets. Fresh KiCad refill leaves only the control's original dangling DIR via warning and 116 footprint-library warnings.

**The flash-bus trial closes QSPI_SD0 but fails the ground-return check.** The capacitor C_DV50 moves 0.10 mm in +X and keeps both prior pad contacts. Two 0.45/0.30 mm through vias connect the flash and MCU data pads. QSPI_SCLK retains both existing ends. QSPI_SD1 uses a third via to join a bottom trace to an 8.706 mm segment on the first inner layer. All 59 placement targets pass. Native copper and Gerber readback show five incomplete nets, zero shorts, zero clearance findings and no lost named joins. All 265 drills match, six top bores meet mask openings, and zero bottom bores meet mask openings.

KiCad 10.0.8 with fresh refill replaces the former flash open with a GND disconnect at native (12.408738, 3.619374) mm. All 1,485 zero-width first-inner ground pairs remain connected in the Gerbers. At 0.20 mm the first-inner foil retains 1,378 of 1,431 prior pairs. At 0.60 mm it retains 903 of 946, and at 1.00 mm it retains 204 of 329. A separate geometry check attributes 25 lost 1.00 mm pairs to the flash-side data via alone. The long QSPI_SD1 segment also narrows the plane. Both defects need a different breakout before adoption.

**The flash return trial restores the KiCad ground connection and still fails the 1.00 mm return-width check.** It keeps QSPI_SD1 on its original path. Its two new QSPI_SD0 vias are at (9.120, 5.024) and (14.496, 2.362) mm. QSPI_SD2 changes locally on the second inner layer. The affected A_MINUS trace stays 0.45 mm wide on the bottom, with its centreline growing from 12.9085 to 13.6015 mm. The 0.10 mm C_DV50 shift and the USB/STEP improvements are included. Fresh native and Gerber checks find 65/70 joined nets, zero shorts, zero copper-clearance violations and zero lost named joins. All 264 plotted drills measure 0.30 mm and have at least 0.45 mm nominal copper lands on all four layers. Six top bores and zero bottom bores intersect the mask openings.

KiCad 10.0.8 refill reports eight unconnected items with zero copper-rule errors. Of the 55 original ground barrels, every previously joined pair survives at widths of 0, 0.20, 0.30, 0.45 and 0.60 mm. At 1.00 mm only 201 of 329 pairs survive on the first inner foil, including when top copper is counted. The two new bores alone retain the original 26-barrel group at 1.00 mm. The new first-inner signal separates that group into groups of 20, four and two. The control remains the reference for further trials. The shunt-return placement corridor check also remains open on both channels.

The supply trial moves C_DRV_LOGIC by 0.62 mm and R_VM_H by 0.85 mm. One 0.45/0.30 mm through via at (−3.65, −14.75) mm powers C_DRV_LOGIC. Three loads still lack 3.3 V at U_MCU.IOVDD1, U_MCU.IOVDD10 and C_IO1.pin1. All 59 electrical placement targets pass. The plotted drills measure 0.30 mm and have lands of at least 0.45 mm on all four layers. Six top bores intersect mask openings. The initial schematic layout repeats the control’s two bounding-box warnings at R_SHUNT_A/C_IADC_B and C_TEMP/D_PWR. The supply trial still needs a new fitted-body and case sweep before any adoption.

**The supply trial fails the ground-return check.** Three of 55 ground barrels near the motor driver lose their first-inner connection to the other 52. At a 0.60 mm test width, the first-inner plane retains 705 of 946 previously joined barrel pairs. Adding top copper brings that to 781 of 946. At 1.00 mm both measurements retain 303 of 329. The USB D+ trial preserves all original pairs at all six widths. This test measures the geometry of return corridors. The driver’s thermal performance and the shunt measurement still require separate qualification.

## Replay and measure

Run from `studies/nema14-jst` with the project Bun dependencies, Python, Shapely 2.1.2 and Gerber inspection dependencies installed. Use new output paths. The replay checks the control copper hash and the complete native output hash against the recorded trial. Each trial starts from the same control.

```sh
study=experiments/compact-routing-checkpoint
bun "$study/build.ts" /tmp/n14-control.circuit.json --conditional-fill
python "$study/trials/replay.py" usb-dp /tmp/n14-dp.circuit.json
python "$study/trials/replay.py" usb-step /tmp/n14-step.circuit.json
python "$study/trials/replay.py" flash-bus /tmp/n14-flash.circuit.json
python "$study/trials/replay.py" flash-return /tmp/n14-return.circuit.json
python "$study/trials/replay.py" flash-bottom /tmp/n14-bottom.circuit.json
python "$study/trials/replay.py" direction-plane /tmp/n14-direction.circuit.json
python "$study/trials/replay.py" driver-bypass /tmp/n14-bypass.circuit.json

for design in control dp step flash return bottom direction bypass; do
  board="/tmp/n14-$design.circuit.json"
  python scripts/inspect-copper.py "$board" "/tmp/n14-$design-native.json" \
    --development-clearance --preserve-joins "$study/conditional-groups.json"
  python mechanical/compact/check-cam-export.py "/tmp/n14-$design-cam" \
    --board "$board" --measure-single-sided-power --report-only \
    --preserve-joins "$study/conditional-groups.json"
done

python "$study/trials/compare-ground.py" /tmp/n14-control.circuit.json /tmp/n14-control-cam \
  /tmp/n14-dp.circuit.json /tmp/n14-dp-cam
python "$study/trials/compare-ground.py" /tmp/n14-control.circuit.json /tmp/n14-control-cam \
  /tmp/n14-step.circuit.json /tmp/n14-step-cam
python "$study/trials/compare-ground.py" /tmp/n14-control.circuit.json /tmp/n14-control-cam \
  /tmp/n14-flash.circuit.json /tmp/n14-flash-cam
python "$study/trials/compare-ground.py" /tmp/n14-control.circuit.json /tmp/n14-control-cam \
  /tmp/n14-return.circuit.json /tmp/n14-return-cam
python "$study/trials/compare-ground.py" /tmp/n14-control.circuit.json /tmp/n14-control-cam \
  /tmp/n14-bottom.circuit.json /tmp/n14-bottom-cam
python "$study/trials/compare-ground.py" /tmp/n14-bottom.circuit.json /tmp/n14-bottom-cam \
  /tmp/n14-direction.circuit.json /tmp/n14-direction-cam
python "$study/trials/compare-ground.py" /tmp/n14-control.circuit.json /tmp/n14-control-cam \
  /tmp/n14-bypass.circuit.json /tmp/n14-bypass-cam
```

The two USB comparisons and the bottom-layer flash comparison exit successfully. The direction trial, the earlier two flash comparisons and the driver bypass comparison exit with a failure and print the lost return pairs. CAM report mode writes the measurements even when electrical release is blocked. The control’s six open nets are DIR, QSPI_SD0, USB_DM, USB_DP, V3V3 and VREF. No production files are issued by this trial.

### Direction route and bottom probe pair

Replay the `dir-probe-pair` trial to build the compact board with 69 of 70 nets connected. The A4988 REF pad on VREF remains open to its resistor divider and filter capacitor. Fresh Circuit JSON, Gerber/Excellon and KiCad 10.0.8 zone-refill checks agree. They found zero shorts and zero copper clearance violations. KiCad recorded one unconnected item and 116 footprint-library warnings.

The BOOT and BOOT ground probes move together to (9.100, −13.960) and (9.100, −15.005) mm. The revised BOOT connection frees the bottom-layer path for DIR. All seven bottom probe labels are closest to their respective probe, with measured ink-to-pad gaps of 0.362–0.707 mm. Pass `--probe-labels experiments/compact-routing-checkpoint/trials/dir-probe-labels.json` to the CAM checker for this trial. The 96 fitted parts are all on top. The underside carries the DNP encoder and seven bare probes. Both encoder capacitors are top-side DNP. The bottom stencil has zero apertures.

The revised bottom QSPI_SD0 trace permits the V3V3 via at (12.5625, 3.2250) mm. The original 55 ground barrels retain all 329 required pairs at 1.00 mm. A direct comparison to the immediate 68-net parent also retains 355/355 pairs at 1.00 mm and all pairs at each smaller screening width. All 270 through vias match 0.30 mm drills and at least 0.45 mm lands on all four copper layers. Both data signals pass through the USB protector and all 32 plotted segments retain their modeled ground reference. The stack impedance, six top-side mask-exposed bores, assembly process and motor first article remain open.

### Fully connected VREF and PD_CFG routing trial

The optional `vref-pd-copper` trial rebuilds all 70 terminal nets on the 31.4 mm board. Native copper and freshly plotted Gerbers agree on every terminal. Refilled KiCad 10.0.8 reports zero unconnected items, shorts, clearance errors and dangling tracks. Its 116 footprint-library warnings remain. Native board SHA-256 is `cc2b19547ab823a374cfca11cb0f35ac155237ff658827f9c27ea79cb7e32f87`. [PCB top SVG](vref-pd-top.svg) · [PCB and motor assembly](vref-pd-assembly.jpg)

VREF reaches the divider through the bottom layer while STEP and DIR keep their local driver connections. The PD_CFG detour uses inner1. KiCad and CAM verify 273 through vias, each with a 0.30 mm drill and at least 0.45 mm of copper land diameter on all four layers. The STEP via at (−5.8125, −13.1625) mm adds a seventh top mask-exposed bore. It intersects the nominal paste opening. The nearby VREF drill has only about 0.016 mm of nominal clearance to its mask opening. Both require a fabrication and stencil tolerance assessment. The bottom stencil has zero apertures. All 96 fitted bodies are top-side. The native build prints overlap warnings for R_SHUNT_A/C_IADC_B and C_TEMP/D_PWR. The final exported supplier body bounds are separated by 11.299 mm and 15.902 mm for those pairs respectively, and their final top courtyards have zero overlap area. The closest of the 4,560 fitted body pairs is BZ1/R_USB_SENSE_H at 0.522 mm nominal.

The draft retains the 69-net `dir-probe-pair` control. Compare its 55 ground-barrel witnesses directly with this trial using `trials/compare-ground.py`. Counts below show pairs that still connect at the specified copper width on the plotted inner1 ground.

| Passage width | Retained pairs |
| --- | --- |
| 0.30 mm | 1431 / 1431 |
| 0.45 mm | 1096 / 1378 |
| 0.60 mm | 713 / 946 |
| 1.00 mm | 329 / 355 |

At 0.45 mm, top copper recovers all 1378 pairs when the comparison permits transitions through actual ground barrels. At 0.60 and 1.00 mm the combined counts equal the inner1 counts. The ground-width check remains a required failing gate. The separate flash-ground connection from via 101 to via 48 measures 1.03486–1.03492 mm on this trial's nominal artwork. Finished copper tolerance remains open. All 32 plotted USB data segments retain a ground reference. Differential impedance, fill and cap process, enclosure fit on an actual rear motor, and connector allocation remain open.

To reproduce the candidate, run `python experiments/compact-routing-checkpoint/trials/replay.py vref-pd-copper /tmp/nema14-jst-vref-pd.circuit.json` from the study directory with the pinned project dependencies. The draft workflow runs native copper, Gerber readback, through-via, bottom legend, USB, fitted-body and ground checks on this exact source. This trial is for engineering review only.

### Ground rail and driver return

The optional `ground-rail-return` trial keeps the 70-net parent and its placement. It moves the 0.25 mm inner1 branch of V3V3 between the original two barrels and restores ground beside its former path. The phase A thermal via moves 0.045 mm toward the center of the driver exposed pad. The full 0.60 mm land now sits inside that pad with 0.041 mm nominal edge margin. The 0.60 mm shunt return measures 4.503 mm from the center of R_SA.pin2 to that barrel. Top and inner1 Gerber copper cover its full swept width with no unrelated hole in the strip. Its bore clears the paste by 0.139 mm nominally.

| Ground width | 69-net reference pairs on inner1 | 70-net parent retained | This trial retained |
| --- | ---: | ---: | ---: |
| 0.45 mm | 1,378 | 1,096 | 1,378 |
| 0.60 mm | 946 | 713 | 903 |
| 1.00 mm | 355 | 329 | 329 |

At widths through 0.30 mm every original pair remains. At 0.60 mm the remaining 43 missing pairs involve the ground barrel at (0.665, −10.555) mm. At 1.00 mm the 26 missing pairs involve the phase A thermal barrel. Including the top copper does not recover these particular pairs. The independent phase B test from the actual center of R_SB.pin2 to the (−3.3670, −6.4027) mm transfer barrel and then the driver measures 5.033 mm against 5.000 mm maximum. Its top centerline also lacks full 0.60 mm coverage up to the barrel. Moving the first barrel alone is limited by the adjacent SENSE2 pad and the inner1 LOGIC_IN feed. Both motor shunts remain electrically connected.

Fresh Gerber and Excellon readback, native copper checks and refilled KiCad 10.0.8 independently find all 70 nets connected and zero shorts or clearance errors. KiCad retains 116 footprint-library warnings. All 273 through vias have nominal 0.30 mm drills and at least 0.45 mm lands on all four layers. Each of the 32 USB segments lies over modeled ground. Manufacturing review remains open for the ground widths, phase B geometry, seven mask-exposed top bores, the selected impedance stack and the physical assembly. Native board SHA-256 is `6c89aa54561c016bfe312c016629c43b5d58be84183f95d64dfb773b86bffd45`.

Rebuild with `python experiments/compact-routing-checkpoint/trials/replay.py ground-rail-return /tmp/nema14-ground.circuit.json` from the study directory. The draft CI applies the same source, Gerber, via, USB, fitted-body, ground and electrical release checks used on its 70-net parent. The default board and the public package are unchanged.

### Paired motor shunt returns

[PCB top view from the paired-shunt replay](shunt-pair-top.svg)

The opt-in `ground-shunt-pair` trial preserves the component placement. Its archived `shunt-pair-pad-escape` parent adjusts three tracks and two ground barrels. A 0.112 mm movement of the 0.45 mm LOGIC_IN bend provides space to route the complete 0.60 mm phase B ground strip from the actual shunt pad center to the driver. Rebuild it with the same replay command, substituting `ground-shunt-pair` as the trial name.

| Fresh artwork measurement | Phase A | Phase B |
| --- | ---: | ---: |
| Pad center to driver thermal barrel, maximum 5.000 mm | 4.5030 mm | 4.9846 mm |
| Return strip width on top and inner1 | 0.600 mm | 0.600 mm |
| Thermal bore to nominal paste | 0.1390 mm | 0.1100 mm |

Run `experiments/paired-shunt-returns/check-plots.py BOARD PLOT_DIRECTORY --checkpoint experiments/compact-routing-checkpoint/ground-shunt-pair.json` with Python. The check reads the two paths from the exact native board, verifies the full swept copper area and excludes unrelated drills. It reconstructs both 0.30 mm thermal drill hits and reads back two matching flashes from a review-only selective-fill overlay. The 0.520 mm stencil web and 49.0% paste coverage are retained. The phase B centerline is 0.0154 mm below its design-length limit. These are nominal plot dimensions. The process still requires a selected board stack, drill and stencil tolerances, and a filled, planar cap process for the applicable bores.

The current trial moves the intervening bend of the 0.45 mm LOGIC_IN trace away from the V3V3 barrel beside the motor driver. It retains all 946/946 reference pairs at 0.60 mm and all 1,378/1,378 at 0.45 mm on inner1 alone. The preceding paired-shunt trial retained 903/946 pairs at 0.60 mm. At 1.00 mm, 329/355 pairs from the 69-net comparison still connect. The missing 26 involve the phase A thermal barrel. The separately frozen release fixture reports 25 missing pairs at that width. These counts measure plane widths between named barrels. Both verified 0.60 mm motor shunt strips pass their own full-width artwork checks.

The tested copper, hole and surface geometry is identical to the preceding paired-shunt trial on every exported layer except inner1 after excluding plot creation timestamps. Both copper checks and refilled KiCad 10.0.8 still report 70 connected nets and zero shorts or clearance violations, with 116 KiCad footprint-library warnings. Seven top-side bores are exposed in the mask. The STEP bore intersects nominal paste, and a neighboring VREF bore clears mask and paste by 0.0162 mm nominally. USB impedance, via process and the physical motor interface remain open.

Native board SHA-256 is `c3971b04cc72fd77981e46d30525852d25485f722b7f404cc5ca9395c3a6b6a0`. The earlier paired-shunt board remains reproducible as `shunt-pair-pad-escape` at `ef484fb6d28294dd942dd5a8c2459b4106facdb1f90466b746c2f42a118b572f`. The existing paired-shunt CI job checks the new board using the same full-width, ground and release criteria.

### Assembly files for the 70-net paired-shunt trial

The [placement review CSV](ground-logic-positions-review.csv) was regenerated from this exact trial with KiCad's position exporter and checked against native part identity, side, XY and rotation. It contains 96 top-side placements. Eight anonymous USB shell paste helpers are filtered. The [fitted BOM](../../../mechanical/compact/assembly-review/fitted-bom.csv) agrees by designator, manufacturer part number, LCSC code and quantity across all 96 placements, including two C165948 USB receptacles. The older single-sided position CSV differs in 85 rows. Machine-specific tape rotations and material allocation still need review.

Run `python mechanical/compact/export-single-sided-positions.py BOARD.circuit.json REFILLED.kicad_pcb OUTPUT.csv` from the study directory. The placement file has SHA-256 `b074f7ca0b96244054c219d2abe28daa0dcf4192376cc91c7cea7fd06dcaabba`. The encoder and seven probe pads are unpopulated on the bottom. Both encoder capacitors are top-side DNP. The [fixed-exit motor harness check](../../../mechanical/compact/reach.md#fixed-exit-harness-release-check) records the open 40 mm service-length and crimp qualifications.

### NEMA14 JST perimeter ground return

Run `python experiments/compact-routing-checkpoint/trials/replay.py perimeter-ground /tmp/nema14-perimeter.circuit.json` from the study directory. The native board SHA-256 is `b288c8897e9f1e166df260b512befd9a2360608989e1887153227389a9ddb18d`. This candidate derives from the paired-shunt checkpoint. The parts, pin assignments, mounting holes and top stencil match that board. PD_CFG runs along the south edge on inner1. DIR joins its existing bottom trace, and STEP changes layers at one relocated through via. The board has 272 through vias with 0.30 mm drills and lands of at least 0.45 mm.

Native copper and the four fresh Gerber layers connect all 70 terminal nets, with zero detected shorts or clearance errors. Independently refilled KiCad 10.0.8 reports zero errors, zero opens and 116 footprint-library warnings. Both 0.60 mm shunt routes pass full-width Gerber readback. At 1.00 mm, the candidate preserves all 355 pairs from the 69-net reference and all 329 pairs in the frozen CI fixture. The phase-A barrel to the flash ground barrel measures 1.03485–1.03489 mm on the inner1 artwork. This leaves about 0.0174 mm per edge under an assumed uniform copper loss. The separate phase-A to phase-B path measures 1.86453–1.86457 mm.

The release remains on hold. Seven top bores are exposed by the mask. The STEP bore intersects paste. Fabrication engineering must establish which bores require a selective epoxy fill and planar plated cap, verify the auxiliary `sk` layer against final drills and accept the stencil and registration tolerances. Both USB polarities pass the ESD flow check and 32/32 data segments have nominal ground underneath. The differential pair and transitions still require qualification on the selected fabrication stack. All 96 fitted parts are on top. The underside carries the DNP encoder and seven bare probes. The motor rear attachment and fixed-lead service reach remain first-article checks.

## NEMA14 JST USB shell slots

The opt-in `usb-shell-slots` candidate uses the HRO TYPE-C-31-M-12 drawing dated December 8, 2020. Each of the two C165948 receptacles has two 0.60 × 1.40 mm and two 0.60 × 1.70 mm plated slots. The supplier-library control used 0.80 × 1.20 mm and 0.80 × 1.50 mm. Those slots fall below the two-to-one length-to-width guideline for the proposed fabrication process. The supplier drawing locates the PCB edge 5.79 mm from the housing locator line, which the candidate preserves. [HRO drawing, sheet 1](https://caeis.etech.fh-augsburg.de/beckmanf/eboard.git/plain/datasheets/hro-type-c-31-m-12-C165948.pdf) · [Fabrication guidance](https://jlcpcb.com/help/article/instructions-for-ordering)

Only the internal apertures of the eight shell lands change. The fitted housing poses, external copper lands, signal-pad shapes, mounting positions and connector edge stay fixed. One TEMP_SDA via moves by 0.0361 mm with its two adjoining traces. Its drill now clears the nearby shell slot by 0.4590 mm against the 0.45 mm minimum. The narrowest plotted annulus at a shell slot is approximately 0.1500 mm. Increasing a long shell land to 2.10 mm to obtain a 0.20 mm end ring would reduce two adjacent clearances below 0.15 mm near J_PD. The fabricator needs to accept the final annulus and slot tolerances.

The supplier-library mesh registered by its two molded locator centers puts all 24 solder tails on the top copper and inside the top mask openings. The eight shell tabs have at least 0.1449 mm nominal clearance to the plotted slot boundary. Shifting the mesh by ±0.05 mm in both axes gives a worst modeled solder-tail land overlap of 99.84%. This sensitivity excludes component, board and assembly process variation. The retained signal lands differ from HRO’s recommended longitudinal footprint. Replacing all lands with the drawing dimensions without rerouting produced two open USB nets and 17 native clearance findings in a separate comparison. Check the selected component lot, paste transfer and solder-joint quality on the first article. [Reference component model](https://modelcdn.tscircuit.com/easyeda_models/assets/C165948.obj)

The candidate replays at native SHA-256 `f5db9cbc55f06014ec7b89957b1b69baa734f37b52b8ce669ec45c10baa42365`. It retains 70/70 native and plotted nets and 272 through vias at 0.30 mm drill and at least 0.45 mm land. Refilled KiCad 10.0.8 found zero errors or unconnected items and 116 library-footprint warnings. All 355 of the control’s 1.00 mm ground witness pairs survive. Both shunt returns and all 59 placement targets pass. Seven top bores still intersect mask openings, five intersect paste, and the USB stack, selective-fill and stencil processes are awaiting acceptance. The original `perimeter-ground` trial replays at its previous hash.

```sh
python experiments/compact-routing-checkpoint/trials/replay.py usb-shell-slots /tmp/usb-slots.circuit.json
python mechanical/compact/check-cam-export.py /tmp/usb-slots-plots --report-only --board /tmp/usb-slots.circuit.json --probe-labels experiments/compact-routing-checkpoint/trials/dir-probe-labels.json
python experiments/compact-routing-checkpoint/trials/check-usb-shell-slots.py /tmp/usb-slots.circuit.json /tmp/usb-slots-plots/drill-L1-L4.drl
```

### NEMA14 JST signal vias clear of solder paste

The opt-in `signal-via-escapes` trial builds from `usb-shell-slots` with the original unlabelled board at native SHA-256 `a3a2d698644d2cd493e06d3d5be1a5776d725100d5787339a94dd50d8be5ddd8`. The copper now connects the status LED supply and flash pull-up pads to their through vias outside the solder openings. Fresh Gerber and drill readback gives these nominal distances from the finished drill drawing to the nearest opening on top.

| Via | Net | New center (mm) | Move (mm) | Mask gap (mm) | Paste gap (mm) |
| --- | --- | --- | ---: | ---: | ---: |
| 54 | DATA_VBUS | −7.84487, 5.48391 | 1.47691 | 0.23717 | 0.23717 |
| 260 | V3V3 | −7.04113, 6.73645 | 0.55057 | 0.07801 | 0.19286 |

The mask exposes five plated bores on top. Three intersect paste, at VM_SENSE via 128, V3V3 via 261 and STEP via 270. The two motor-driver ground bores 187 and 192 lie inside exposed copper and clear the paste apertures. Nine bores enter a 0.075 mm mask/paste registration sensitivity screen across both faces. Via 260 clears that example mask shift by 0.00301 mm. The production registration and fill/cap process still need acceptance. On a 0.025 mm search grid within ±4.5 mm of each remaining signal via, the fixed top copper provided zero reachable through-via centers meeting the same mask, paste, drill and copper guards. Other placements or reopened traces could change that result.

The first two-via layout lost 228 of the immediate parent's 946 ground connections at 0.60 mm. Restoring local first-inner copper inside the vacated via clearances retained all 946 and all 355 of the 1.00 mm ground connections. The comparison retained the full parent set on inner1 and on inner1 plus top at each of six widths. The limiting flash ground measures 1.03485 mm nominal. The four-layer process and etch tolerance remain open.

All 70 nets connect in native copper and fresh Gerbers with zero shorts and spacing violations. Refilled KiCad 10.0.8 reports zero errors, zero unconnected items and 116 library-footprint warnings. All 272 through vias have a 0.30 mm drill and at least a 0.45 mm land. Both USB data signals pass through the ESD protector and all 32 plotted segments retain their modeled ground reference. The 59 placement targets and the routed motor-shunt checks pass. Only trace, via and copper-pour records differ from the parent. The PCB footprint, placement, mechanical CAD and assembly inputs match the parent exactly. A fabrication release still requires stack impedance, the selective-fill and stencil process, accepted parts allocation and first-article checks.

To reproduce the board and surface measurements in a fresh output directory, run:

```sh
python experiments/compact-routing-checkpoint/trials/replay.py signal-via-escapes /tmp/signal-vias.circuit.json
python mechanical/compact/check-cam-export.py /tmp/signal-via-plots --report-only --board /tmp/signal-vias.circuit.json --probe-labels experiments/compact-routing-checkpoint/trials/dir-probe-labels.json
python experiments/compact-routing-checkpoint/trials/check-via-surfaces.py /tmp/signal-vias.circuit.json /tmp/signal-via-plots experiments/compact-routing-checkpoint/signal-via-escapes.json
```


### USB legends on the routed board

The signal-via-escapes replay adds bottom-side knockout text centered under the two USB mouths.
Viewed from underneath with the ports at the top, DATA is on the left (J_DATA) and POWER is on the right (J_PD).
The labelled Circuit JSON SHA-256 is `fb17c5ed6a15a673c9fb257bd1d6b2aec2297093e46b4a3292a01237a38c50b9`.
Only two bottom silkscreen records differ from the published 0.1.3 board.
The plotted boxes are 3.268 × 1.200 mm and 3.960 × 1.200 mm respectively.
Both clear the board edge by 0.900 mm. Their nearest bottom mask openings are 2.091 and 1.745 mm away.
The bottom stencil is empty. After normalizing export timestamps, B_SilkScreen is the only changed Gerber or drill file.

![Bottom Gerbers viewed from underneath, before and after the USB port markings](usb-port-legends.png)
