# NEMA14 JST Two PCB Holes: USB-C symmetry

**Status: ORDERED (v0.1.29). Update 27 (v0.1.31) adds the case, system diagram and drawings; the board is unchanged.** Fabrication files are in `fab/`. Order with the settings under [Ordering](#ordering). Not yet hardware-tested: build 5 boards first.

Baseline: `@tsci/AnasSarkiz.nema14-jst` 0.1.4, copied byte-for-byte into `baseline/` (272 vias, 70/70 nets, 31.4 × 31.4 mm, holes at (+13, −13) and (−13, +13)). In the 0.1.4 file, native `@tscircuit/checks` reports 16 traces inside the 3.2 mm-radius screw keepouts, 5 vias in pads, and 2 ports that are joined by pour rather than by a trace (`artifacts/drc-baseline.json`).

![Before and after, top view, USB edge at the bottom](artifacts/before-after-top.png)

## Placement

| | 0.1.4 | This branch |
|---|---:|---:|
| DATA centre (x) | +10.35 mm | **+9.15 mm** |
| POWER centre (x) | −4.75 mm | −4.75 mm (unchanged) |
| Centre spacing | 15.10 mm | 13.90 mm |
| Nominal gap between two 10.5 mm plugs | 4.60 mm | 3.40 mm |
| Offset of the port pair from board centre | 2.80 mm | 2.20 mm |

The table above is the first placement; Update 3 below supersedes it (DATA at +9.35). Exact moves are in `placement.json`. C_IO10, R_REF_L and R_STATUS_PD_R are stacked vertically in the 1.2 mm channel that remains between D_TVS and DATA. R_PG, R_BUZZER_PD and R_USB_SENSE_L move into the 1.37 mm strip that DATA frees at the +X edge (left when looking into the ports). Every other part stays where it was.

### Why this position
* **Full symmetry is impossible with this bolt pattern.** With a 3.0 mm plug gap, symmetric ports sit at ±6.75 mm. At −6.75 mm the POWER receptacle overlaps the Ø5.8 mm column at (−13, +13) by 1.58 mm. In 0.1.4, POWER already clears that column by only 0.43 mm. Both diagonals put one through-PCB column in a corner on the port edge.
* **DATA does not move further.** A 3.0 mm gap plus about 0.2 mm of lateral play per plug requires at least 13.9 mm between centres.
* **A −1.0 mm shift is not used.** Once components must clear the Ø5.8 mm boss by 0.3 mm (`search.py`, the same as the existing 3.2 mm-radius keepout), no legal spot is left for R_PG (0603) anywhere on the board. At −1.2 mm the freed +X strip fits it.

## Update 27: case, system diagram and drawings (v0.1.31)

![Before and after: 3D tab](artifacts/viewer-0130-before-after.png)
![Assembly and exploded drawing sheets](artifacts/viewer-0130-drawings.png)
![System diagram](artifacts/viewer-0130-system.png)

* **Case** (`enclosure/`, version 4): printed spacer and lid, 35 × 35 × 14 mm, closed corners. 2 × M3 × 35 through lid, board, spacer and motor; 2 × M3 × 25 button head through spacer and motor.
* **Viewer build** (`publish/`): this folder is the tscircuit package. `enclosure/viewer/build.sh` rebuilds it: `assets.py` makes the GLB files, `sheets.py` the drawing sheets and the links from system blocks to parts.
* **Board unchanged.** `enclosure/viewer/board.circuit.json` differs from the ordered v0.1.29 file only in: 3D position of the two USB-C models (0.40 mm back, legs in their slots), the value label of R_PD_CFG (56 kΩ → 6.8 kΩ, the fitted part), and the two ports marked as overhanging the edge on purpose. Copper, parts and `fab/` are the same.
* In the separate case build, five small parts (R_STATUS_R, R_BULK_T, Q_BULK, D_BULK_Z, D_BULK_CLAMP) use the model of another part with the same package. The main 3D tab uses their own models.
* **Not done:** a real print, real cables, the motor's rear screw thread.

## Update 26: v0.1.28 review fixes (R_PG, C_IO10, BOOT pads at 2.54 mm)

![Before and after: R_PG, C_IO10 and the bottom BOOT pads](artifacts/review-0128-clearances-boot-pads-before-after.png)

* **R_PG moved clear of the CH224A.** R_PG sat 0.045–0.095 mm from the U_PD body (depending on the 4.9–5.0 mm body length), and its left pad reached under the body edge. It moves from (−9.60, 7.15) to (−9.10, 7.50), turned 180°. The body is now 0.55 mm from the IC body and the nearest pad edge is 0.33 mm away.
  * Its PD_GOOD pad now sits on the existing PD_GOOD via (one more via in pad; filled and capped vias are already in the order settings). Its V3V3 pad is fed by a new 1.6 mm top trace from the existing V3V3 via.
* **C_IO10 moved away from D_TVS.** C_IO10 moves 0.2 mm toward the RP2040, from (2.747, 9.70) to (2.747, 9.50). The gap to the D_TVS body goes from 0.105 mm to 0.305 mm.
  * 0.2 mm is the most that fits. At 0.25 mm the LED_B trace would be 0.147 mm from the C_XIN pad.
  * The LED_B via moves from (2.43, 8.65) to (2.10, 9.02). C_IO10's V3V3 via stays in its pad and moves with it. A short piece of the V3V3 inner-layer trace is rerouted around the LED_B via.
* **BOOT pads for a jig.** A BOOTSEL button doesn't fit on the top side:
  * The smallest switch with a published land pattern (E-Switch TL3780, 3 × 2 mm) is about 0.1 mm too long for the only low-traffic spot, next to J_MOTOR, and would sit on the QSPI_SS via and a V3V3 link.
  * The other free spot would need five vias moved.
  * Instead the two bottom pads are rebuilt for a pogo-pin claw: **TP_BOOT at (9.80, −8.55) and TP_BOOT_GND at (9.80, −6.01)**, 1.1 mm round, 2.54 mm pitch, labelled BOOT and GND in bottom silkscreen. Short them while plugging in DATA USB to force the USB bootloader.
  * They are 5.9 mm in from the J_MOTOR edge. No pair of 1.0 mm pads fits closer to an edge near the BOOT net.
  * The BOOT net reaches the new pad over about 7 mm on inner 1, past the (13, −13) screw hole. The ground plane stays in one piece after the re-pour.
* **Not changed:** the review's rotation checks (D_TVS, Q_BULK, U_BUCK) are for JLCPCB's assembly preview. D_TVS's cathode pad is the one on PD_VBUS at (1.625, 10.055), the pad further from the board edge.
* **Checks:** 71/71 nets connected, no clearance below 0.15 mm, 0 dangling traces, 0 unconnected ports, no silkscreen on pads. Native checks match Update 25 except +1 via in pad (R_PG) and −1 keepout-overlap finding. Inner 1 reads back identical to the board. BOM is unchanged; the CPL changes on two lines (R_PG, C_IO10) and matches the board for all 97 parts.

## Update 25: flash priced from JLCPCB, BY25Q16ESMIG(R)

![Before and after, schematic sheet 2: U_FLASH W25Q16JVUXIQ → BY25Q16ESMIG(R)](artifacts/flash-by25q16-before-after.png)

* **Correction to Update 23.** W25Q16JVUXIQ was chosen on its LCSC price (about $0.22). JLCPCB's v0.1.27 quote charges $91.89 per 100 boards for it ($0.92 each), slightly more than the original GD25Q16EEIGR, so it saved nothing.
* **U_FLASH is now BOYAMICRO BY25Q16ESMIG(R) (C50176342).** JLCPCB lists it at about $0.11 each, which saves about $0.81 per board, or about $81 per 100.
* **Same spec class:** 16 Mbit (2 MB), 2.7–3.6 V, quad SPI, up to 108 MHz (the RP2040 runs its flash at about 62.5 MHz by default), −40 to +105 °C.
* **Drop-in replacement.** Same USON-8 2×3 mm package and standard SPI-flash pinout (CS, IO1, IO2, GND / IO0, CLK, IO3, VCC). Copper, Gerbers and CPL are unchanged. Only the BOM line, the part number and the sheet-2 labels change.
* **Firmware:** the chip supports Write Status Register 01h/31h/11h, the commands the RP2040's `boot2_w25q080` uses to enable quad mode.
* **To check on the next quote:** JLCPCB's page showed no stock count, so confirm it's in stock for the batch size.
* The 3D view keeps the GD25Q16 model, which is the same 2×3 mm USON-8 body.

## Update 24: cheaper buck inductor (FNR4018S4R7MT)

![Before and after: L_BUCK part comparison](artifacts/inductor-fnr4018-before-after.png)

* **L_BUCK changes from Bourns SRN4018-4R7M (C780206, $0.31) to Changjiang FNR4018S4R7MT (C167806, about $0.045).** That saves about $0.26 per board.
* **Drop-in replacement.** Same 4.0 × 4.0 × 1.8 mm two-terminal body and value (4.7 µH ±20%). The existing pads (1.4 × 4.2 mm, 2.8 mm apart) cover its terminals. Copper, Gerbers and CPL are unchanged. Only the BOM line and the part number change.
* **Rating:** 1.8 A rated, 2.2 A saturation (was 1.9 A / 2.0 A). DCR is 117 mΩ (was 84 mΩ). L_BUCK only feeds the 3.3 V rail (RP2040, LEDs, driver logic), well under 0.5 A, so the extra loss is negligible.
* The 3D view keeps the SRN4018 model, which is the same body size.

## Update 23: cheaper QSPI flash (W25Q16JVUXIQ)

![Before and after, schematic sheet 2: U_FLASH GD25Q16EEIGR → W25Q16JVUXIQ](artifacts/flash-w25q16-before-after.png)

* **U_FLASH changes from GD25Q16EEIGR (C2986331, about $0.90) to Winbond W25Q16JVUXIQ (C2843335, about $0.22 at 100+).** That saves about $0.68 per board, or about $68 per 100 boards, and makes the flash no longer the most expensive line.
* **Drop-in replacement.** Same USON-8 (2×3 mm, 0.5 mm pitch) package and the same standard SPI-flash pinout as the existing footprint: CS, IO1, IO2, GND / IO0, CLK, IO3, VCC, plus the exposed pad. Copper, Gerbers and CPL are unchanged. Only the BOM line, the part number and the sheet-2 labels change.
* **Firmware:** this is the flash family the Raspberry Pi Pico uses, so the default RP2040 second-stage boot (`boot2_w25q080`) works unchanged.
* The 3D view keeps the GD25Q16 model, which is the same 2×3 mm USON-8 body.

## Update 22: two resistors moved in from the board edge

![Before and after: R_STATUS_PD_R and R_BUZZER_PD moved in from the +X edge](artifacts/edge-resistors-before-after.png)

* **R_STATUS_PD_R** (LED_R pull-down) moves from (15.13, 14.66) to (14.55, 13.80). Its pads were 0.30 mm from the side edge and 0.33 mm from the front edge. They are now 0.88 mm and 1.18 mm. Its LED_R trace is shortened to the same via. Its GND trace is now an L to the same GND via.
* **R_BUZZER_PD** (BUZZER_GATE pull-down) moves from (15.13, 8.75) to (14.75, 8.20). Its pads were 0.30 mm from the edge and are now 0.68 mm. Both traces are shortened to the same via and route. It sits 0.55 mm lower so the GND via (14.53, 9.18) stays off its pad.
* Both parts keep the same orientation and pin order. Only these two CPL lines changed.
* **Checks:** 71/71 nets connected, no clearance below 0.15 mm, 0 dangling traces, 0 unconnected ports, no silkscreen on pads. The native check list is identical to Update 21. Inner 1 reads back identical.

## Update 21: v0.1.23 review fixes (shield-leg paste, C_IO10 vs D_TVS, stale GitHub links)

![Before and after: J_PD shield-leg paste, C_IO10 clear of D_TVS](artifacts/review-0123-paste-cio10-before-after.png)

* **POWER USB-C shield-leg paste moved 1.25 mm.** When J_PD moved to x +8.10 for the 12.85 mm spacing (Update 17), the four paste openings on its shield legs (`pcb_solder_paste_20/22/24/26`) stayed at the old position, 1.25 mm toward +X. Paste would have been printed beside the legs and across nearby copper, with a bridge risk. They are now centred on the legs at x 3.775 and 12.425, the same as J_DATA's. The published `fab/` Gerbers had the same offset. They are regenerated, and all eight shield-leg openings now sit on their holes.
* **C_IO10 no longer overlaps D_TVS.** The 12.85 mm move also narrowed the gap between D_TVS and J_PD. C_IO10's 0402 body sat 0.13 mm inside the SMF body of D_TVS.
  * C_IO10 moves to (2.747, 9.70), still vertical. Its body now ends 0.10 mm below the D_TVS body. Its V3V3 pad is 0.158 mm from the J_PD shield leg.
  * Its V3V3 via moves into the pad centre (via-in-pad, covered by the epoxy-filled, capped via option under Ordering). The GND pad runs straight into the GND shield leg.
  * To make room, the LED_B via moves 0.1 mm down to (2.43, 8.65), and one BUZZER_GATE bend on inner 2 moves 0.3 mm.
  * The 0402's nominal courtyard (1.04 mm wide) is wider than the 0.95 mm gap. It still touches the D_TVS courtyard and J_PD's EH2 leg. That is the one new native finding (component overlap). The bodies and copper are clear.
* **Stale GitHub files.** The tscircuit package README linked to commit 4231a8f, which still had the 56 kΩ / 15 V BOM. It now links to this branch. The repository root README and `artifacts/` belong to the older NEMA14_RP2040 1.13 board. A banner there now points to this folder's `fab/` as the only files to order from.
* **Checks:** 71/71 nets connected, no clearance below 0.15 mm, 0 dangling traces, 0 unconnected ports. Native checks are the same as Update 19, plus 1 via in pad (C_IO10 V3V3) and 1 courtyard overlap (above). Inner 1 reads back identical. BOM and CPL match the board (97 parts). Only the C_IO10 CPL line changed.

## Update 20: 9 V at power-up, firmware motor interlock

![Before and after, schematic sheet 1: R_PD_CFG 56 kΩ → 6.8 kΩ](artifacts/pd-9v-startup-schematic-sheet-1-before-after.png)

* **Power-up request is now 9 V, down from 15 V.** R_PD_CFG (CFG1) changes from 56 kΩ (C25796) to 6.8 kΩ (0402WGF6801TCE, C25917). Same 0402 footprint and position, so copper, Gerbers and CPL are unchanged. Only the BOM line and the schematic change.
  * 5 V at power-up isn't possible with I2C kept. The CH224A only enables I2C in single-resistor mode, and that mode's lowest setting is 9 V (6.8 kΩ). A 5 V start needs CFG1 tied high, which turns CFG2/CFG3 into voltage-select pins and loses I2C.
  * Firmware still selects 5/9/12/15/20 V with register 0x0A after boot.
* **Motor interlock is in firmware, not hardware.** R_SLEEP (10 kΩ pull-down) already holds the A4988 asleep from power-up until GPIO9 drives SLEEP high, and PD_GOOD already reaches GPIO10. Firmware must keep SLEEP low until GPIO10 reads low (PG is open-drain, active low), and drop SLEEP if it goes high. The schematic note on sheet 1 says this.
  * I tried a hardware interlock: an N-FET on SLEEP gated by PD_GOOD, plus a 1 kΩ series resistor from GPIO9. There is no room for the two parts. Placements left of the RP2040, next to R_SLEEP, inline on the SLEEP trace and in the lower-left corner all left 2–4 nets (PD_GOOD, SLEEP_IO, STEP, I2C_SCL, SWDIO, DATA_VBUS) unroutable, or put pads 0.08 mm from other pads.
* **Q_BULK stays the 30 V DMP31D0UFB4-7B.** No 40 V P-FET exists in its DFN1006-3 package. The 40 V parts with a low enough threshold for the −2.8 V gate drive at 9 V (C49108755, C5122018) are SOT-23, about 6× the area, in the same full area. The surge risk is only before the PD contract (Q_BULK is off then), so it stays a bench check (see Update 19).

## Update 19: full board review (v0.1.21)

I reviewed the whole board again after Updates 16–18 and fixed what I found:

* **No copper inside the screw keepout.** Two traces ran up to 0.25 mm into the top/bottom keepout around the (−13, +13) motor screw: PD_VBUS on the top layer and STEP on the bottom layer. Both are rerouted outside it. Copper on top and bottom now stays outside the 3.2 mm keepout radius, at least 0.45 mm from the edge of an M3 screw head. The native check still lists 15 keepout findings; they are inner-layer traces (the keepout covers only top and bottom) or top/bottom traces 0–0.15 mm outside the edge.

![Keepout before/after](artifacts/review-0121-keepout-before-after.png)

* **Schematic NC markers fixed.** GPIO11 (now LED_B) and GPIO23 (DATA_PRESENT) still had "not connected" crosses left over from older versions. GPIO3, now unused, had none. The crosses now match the connections exactly: every unused pin has one and no connected pin does.

![Schematic NC markers before/after](artifacts/review-0121-schematic-nc-before-after.png)

* **Checked and OK:**
  * 71/71 nets connected; nothing closer than 0.15 mm; no trace narrower than 0.15 mm.
  * Ground pour intact; 0 dangling traces; 0 unconnected ports.
  * Every IC pin is either on a net or marked NC.
  * Each schematic net-label group carries a single net.
  * Inner 1 Gerber reads back identical.
  * BOM and CPL match the board: 97 placed parts, plus 7 test pads and 3 encoder parts not placed.
  * All 3D models sit on their footprints with no tilt.
  * No silkscreen on pads.
  * The A4988 sense-resistor paths are 0.32–0.45 mm, and the PD_VBUS power path is 0.3–0.45 mm.
* **Known and accepted:**
  * Both USB-C shells overhang the board edge by 0.72 mm (by design).
  * Three vias touch pads: two thermal vias in the A4988 exposed pad, and one same-net STEP via at the edge of a pad. All are covered by the epoxy-filled, capped via option.
  * The C_IO10 decoupling path to IOVDD10 is about 6 mm. This is fine for a 100 nF bypass cap, but longer than the other IOVDD caps.
  * Each J_PD VBUS pin connects with a 0.25 mm × 1.4 mm stub. That is fine for USB-PD currents on such a short run.

## Update 18: 3D models back on the board

Seven parts added in Updates 13–14 had their 3D model tilted by several degrees and shifted by a few millimetres, so they floated off the board in the 3D view: R_USB_DET_H, R_USB_DET_L, Q_BULK, R_BULK_G, R_BULK_T, D_BULK_Z and D_BULK_CLAMP. The model's x/y position offset had been copied into its x/y rotation. Rotation x/y and the model origin offset are now 0, like every other part. Only the 3D view changes; copper, BOM and CPL are unchanged.

## Update 17: USB-C ports 12.85 mm apart (NEMA-series standard)

![Before and after: port spacing 14.10 → 12.85 mm](artifacts/usb-1285-ports-before-after.png)

Every NEMA controller now uses the same USB-C spacing: **12.85 mm centre to centre** (2 × 8.94 mm shells, 3.91 mm shell gap).

* **Placement:** J_DATA stays at x −4.75. J_PD (POWER) moves 1.25 mm toward it, from x +9.35 to **x +8.10**.
  * The pair is not centred on the board (it is centred at x +1.675). On this 31.4 mm board, centring is impossible: at ±6.425 the J_DATA shell leg would land inside the motor screw hole at (−13, +13).
* **⚠️ Firmware change: LED_B moved from GPIO3 to GPIO11.** At the new position, J_PD's pin row sits right above the RP2040 top pins. GPIO3 can no longer escape. GPIO11 was unused and escapes up the free channel at the left of J_PD. GPIO11 is PWM5 B, so dimming still works. Update the firmware pin map: `LED_B = 11` (was 3). GPIO3 is now unused.
* **Parts moved to make room:**
  * C_IO10 (IOVDD10 100 nF) moved to (2.65, 10.25), in the channel beside J_PD.
  * R_PG (PG pull-up) moved from the right edge to (−9.60, 7.15), near the CH224A. PD_GOOD no longer crosses the board.
  * D_BUZZER (buzzer flyback diode) moved from the bottom-right corner to (−7.30, −0.55), beside BZ1 and Q_BUZZER. BUZZER_SINK shrinks from 63.5 mm to 8.6 mm, and the diode now clamps right at the buzzer.
  * D_PWR shifted 0.15 mm left to clear D_BUZZER's body.
* **Routing:** the J_PD area was ripped up and rerouted. CC1/CC2 drop to vias right above their pins. The two VBUS pins are joined by a 0.3 mm top-layer bridge above the CC vias. STEP, PD_GOOD and LED_B escape through vias in the strip between the RP2040 and J_PD.
  * USB D+ is 34.7 mm and D− 32.4 mm (2.3 mm skew, down from 9.3 mm).
  * Trace length is 2135 mm, down from 2219 mm. There are 321 vias, down from 322.

![Before and after: flyback diode moved beside the buzzer](artifacts/usb-1285-flyback-diode-before-after.png)

* **Checks:** 71/71 nets connected, no clearance below 0.15 mm, no trace below 0.15 mm.
  * Native checks improved on Update 16: 16 screw-keepout findings (from 17), 3 vias in pads (from 4), 2 USB-C overhangs.
  * 0 dangling traces, 0 unconnected ports, schematic groups single-net. The inner 1 Gerber reads back identical. BOM unchanged; CPL matches the board (97 parts).
* **Enclosure:** the POWER opening moves 1.25 mm toward DATA.

## Update 16: v0.1.18 review fixes (buzzer collision, zener stock, silkscreen on pads)

![Before and after: D_BULK_CLAMP moved clear of the BZ1 body](artifacts/review-0118-clamp-buzzer-before-after.png)

* **D_BULK_CLAMP no longer sits under the buzzer.** At (−13.59, −7.60) its pads were inside the 5 × 5 mm MLT-5020 body (BZ1 body x ≥ −13.56). It moved to the reviewer's suggested (−14.25, −7.30). Its pads now stay 0.04 mm outside the BZ1 courtyard and 0.42 mm from the body. BULK_GATE and its PD_VBUS link were rerouted, and the GND pour was rebuilt.
* **Both zeners swapped to in-stock parts** (same SOD-882 footprint, same values):
  * D_BULK_CLAMP: PZU6.8BL (C553780, 0 in stock) → **BZX884-B6V8,315 (C551212)**.
  * D_BULK_Z: PZU5.6BL (C553761, 2 in stock) → **BZX884-B5V6,315 (C456143)**.
  * Check stock again on the day you order.
* **No silkscreen on exposed copper.** `scripts/silkclip.py` trims every silkscreen line where it crosses a pad or plated hole, with 0.05 mm clearance. It also moves the U_PD and Q_BULK pin-1 dots just off their pads, so the polarity marks stay. Most hits were around the inrush parts (C_BULK, Q_BULK, R_BULK_G, R_BULK_T, D_BULK_Z) and Q_STATUS_G.

![Silkscreen crossing pads (red) before and after](artifacts/review-0118-silk-on-pads-before-after.png)

* **Checks:** 71/71 nets connected, no clearance below 0.15 mm, native checks the same as Update 15 (17 screw-keepout findings, 4 vias in pads, 2 USB-C overhangs), 0 dangling traces, 0 unconnected ports, schematic groups single-net. The inner 1 Gerber reads back identical. BOM and CPL match the board (97 parts).
* **Still to check on the first boards (no design change):**
  * Inrush: C_BULK is switched in only after the PD contract, but nothing limits the current when it connects. Measure the USB-C current at 9, 15 and 20 V, and check that Q_BULK stays cool.
  * Surge headroom: the SMF22A can clamp up to 35.5 V. That is above Q_BULK's 30 V V_DS and right at the A4988's 35 V. A fast surge above about 30 V on VBUS is the risk. Normal PD voltages are fine.
  * In the JLCPCB preview, check the orientation of Q_BULK, D_TVS, the two zeners and U_BUCK.
  * Order the board with epoxy-filled, capped vias (see Ordering).

## Update 15: firmware-selectable PD voltage (5/9/12/15/20 V)

![Before and after: CH224A I2C, VREF divider at the driver, 9-20 V inrush gate](artifacts/pd-voltage-select-before-after.png)

Like the reference RP2040 motor controller, firmware can now choose the USB-C PD voltage. That board drives a CH224K's three config pins from GPIOs. Here the CH224A is controlled over I2C instead, so no extra GPIOs are needed.

* **I2C link:** U_PD CFG2/SCL and CFG3/SDA join the RP2040 I2C bus on GPIO5/GPIO4. The bus already has 4.7 kΩ pull-ups and the optional AS5600 at 0x36. The nets are renamed I2C_SCL/I2C_SDA, and the resistor names R_TEMP_SDA/SCL are kept. The CH224A answers at 0x22 or 0x23 (scan both).
  * At power-up CFG1 requested 15 V (56 kΩ). Update 20 changes this to 9 V (6.8 kΩ).
  * Firmware writes register 0x0A to change the request: 0 = 5 V, 1 = 9 V, 2 = 12 V, 3 = 15 V, 4 = 20 V. The CH224A supports single-byte writes only.
  * Register 0x09 reports the protocol status. Register 0x50 reports the source's maximum current for the active PD level, in 50 mA steps.
* **20 V allowed:** D_TVS is now SMF22A (22 V stand-off, 35.5 V clamp, C169431), up from SMF18A. Everything else on PD_VBUS is rated ≥ 30 V: C_BULK 35 V, A4988 35 V, AP63200 32 V, Q_BULK 30 V.
* **Inrush gate for 9-20 V:** the 10 V zener from Update 14 would keep C_BULK out at 9 V and over-drive the gate at 20 V. The gate network is now:
  * R_BULK_G 100 kΩ from source to gate.
  * D_BULK_CLAMP (PZU6.8BL, 6.8 V, C553780) from source to gate, limiting Vgs inside the FET's ±8 V rating.
  * R_BULK_T (22 kΩ, C25768) in series with D_BULK_Z (now PZU5.6BL, 5.6 V, C553761) from gate to GND.
  * Result: Vgs = −(VBUS − 5.6 V) × 100k/122k, clamped at −6.8 V. That's about 0 V at 5 V (off), −2.8 V at 9 V, −5.2 V at 12 V and −6.8 V at 15-20 V.
  * C_BULK still follows VBUS up at the charger's own ramp rate.
* **Why VREF moved:** I2C_SCL lives under the RP2040, and the long VREF trace from R_REF_L at the USB edge down to the A4988 walled that area off on every layer. R_REF_L now sits beside the driver at (2.3, −13.2), so VREF is a short local net with less motor noise on the current limit. The value is unchanged: VREF = 0.67 V, 0.351 A.
* **Other moves:** R_CC2 (DATA CC2 5.1 kΩ) moved to (−9.1, 6.4) near J_DATA, and its old spot holds R_BULK_T/D_BULK_CLAMP. The DATA_CC2 detour through the lower-left corner is gone. The encoder's SCL branch and DATA_CC2 were rerouted.
  * I2C_SCL crosses inner 1 (the ground plane) for about 13 mm. The plane stays in one piece, but it is no longer solid under that line. That's fine for 100/400 kHz I2C.
* **Firmware:** read VM_SENSE (GPIO28, 100k/10k) after each voltage change. It reads about 0.82 V at 9 V and 1.82 V at 20 V once C_BULK is connected. Change the voltage with the A4988 disabled, as on the reference board.
* **Checks:** 71/71 nets connected, no clearance below 0.15 mm, no trace below 0.15 mm, native checks the same as before (17 screw-keepout findings, 4 vias in pads, 2 USB-C overhangs), 0 dangling traces, 0 unconnected ports, schematic groups single-net. Inner 1 Gerber reads back identical. BOM and CPL match the board (97 placed parts).
  * The new gate parts sit 0.07 mm from same-net pads (TH to TH, gate to gate). That's electrically fine, and the bodies are ≥ 0.5 mm apart.
  * New extended parts at JLCPCB: SMF22A and the two zeners (the 22 kΩ is basic).
  * Schematic sheets 1 and 4 updated (`artifacts/pd-voltage-select-schematic-sheet-*-before-after.png`).

## Update 14: USB-C inrush fixed (C_BULK switched in after the PD contract)

![Before and after: Q_BULK, R_BULK_G and D_BULK_Z in front of C_BULK](artifacts/inrush-fet-before-after.png)

* **Problem:** C_BULK (47 µF) sat directly on POWER VBUS, so a charger saw about 58 µF at attach. The Type-C limit before a PD contract is 10 µF, and some chargers drop out or refuse to negotiate.
* **Circuit:** Q_BULK (DMP31D0UFB4-7B, 30 V P-channel, C5248911) now sits between PD_VBUS (source) and a new net VBULK (drain). VBULK carries C_BULK+ and the VM_SENSE divider (R_VM_H). R_BULK_G (100 kΩ, C25741, already in the BOM) pulls the gate up to PD_VBUS. D_BULK_Z (PZU10BL, 10 V zener, C553576) holds the gate at 10 V once VBUS is above it.
  * At 5 V (before the contract) the zener does not conduct, Vgs = 0 and C_BULK is disconnected. About 11 µF is left on POWER VBUS at attach, mostly C_BUCK_IN, which feeds the 3.3 V buck through D_PD.
  * When the charger steps to 15 V, Q_BULK turns on from about 11 V and Vgs settles at about −5 V. The cap charges while VBUS rises, so the peak current is set by the charger's own slew rate (≤ 30 mV/µs → ≤ 1.4 A for ~0.1 ms) and by the small FET.
  * Q_BULK's body diode points from VBULK to VBUS, so the 5 V rail can never charge C_BULK through it.
  * No signal from the PD chip is needed. The CH224A PG pin shares a 3.3 V pull-up with GPIO10, so gating from it would have needed an extra transistor and a long trace.
* **Firmware:** VM_SENSE (GPIO28) now reads VBULK. It reads about 0 V until C_BULK is connected and about 1.36 V at 15 V. Enable the A4988 only once VM_SENSE shows the 15 V rail; this also confirms the bulk cap is in.
* **Trade-offs:** Q_BULK is a small 1 Ω (max) FET in series with the bulk cap. C_VM (100 nF) still sits right at the driver, and at 0.35 A per phase this is fine. The FET absorbs about 5 mJ once per attach (½·47 µF·15²). The two new parts are JLCPCB extended parts (about $3 each for setup). Check stock and the zener's polarity mark in JLCPCB's placement preview.
* **Placement:** the three parts sit where the power LED D_PWR was, just above C_BULK. D_PWR moved to (−9.0, −0.8), beside R_PWR_LED. STATUS_R_C, ENABLE_N, PWR_LED_A and a short V3V3 link were rerouted around them.
* **Schematic:** sheet 4 shows Q_BULK, R_BULK_G and D_BULK_Z with notes; C_BULK+ and R_VM_H are labelled VBULK (`artifacts/inrush-fet-schematic-sheet-4-before-after.png`).
* **Checks:** 70/70 nets connected, no clearance below 0.15 mm, no trace below 0.15 mm, native checks the same as before (17 screw-keepout findings, 4 vias in pads, 2 USB-C overhangs), 0 dangling traces, 0 unconnected ports, schematic groups single-net. Inner 1 Gerber reads back identical. BOM and CPL match the board (95 placed parts). The new 0402/DFN parts' courtyards overlap each other and C_BULK's courtyard, but their pads are 0.16–0.23 mm apart and their bodies clear the C_BULK can.

## Update 13: USB detection restored, RGB LED on 3V3

![Before and after: DATA_PRESENT divider, GPIO23 route and RGB anode](artifacts/usb-detect-rgb-3v3-before-after.png)

Fixes three points from the 0.1.15 review.

* **DATA_PRESENT on GPIO23.** R_USB_DET_H and R_USB_DET_L (5.1 kΩ each, C25905, already in the BOM for the CC pull-downs) divide DATA_VBUS onto GPIO23. A DATA cable reads 2.2 to 2.6 V (logic high); with only the POWER port the pin is pulled low. The low 5.1 kΩ values keep the pin low even if D_DATA's reverse leakage rises when hot, about 0.5 V at 100 µA. The divider sits at (−3.0, −0.2). Firmware: GPIO23 as a plain input, high = DATA cable attached.
* **RGB LED works on POWER alone.** D_STATUS's common anode moves from DATA_VBUS to 3V3. Green and blue are rated 2.8 to 3.9 V at 20 mA, so their resistors drop from 1 kΩ to 100 Ω (C25076). Red drops to 470 Ω (C25117), which keeps the colours roughly balanced at 1 to 5 mA. Expect green and blue to be dimmer than before and to vary a little from part to part. Both new values are JLCPCB basic parts.
* **Stall detection wording corrected.** The A4988 holds each winding at its current limit, so a stalled motor draws about the same current as a running one. The SENSE1/SENSE2 → GPIO26/27 reading catches overcurrent, shorts and an open winding, not a stall. Reliable stall detection needs position feedback from the AS5600 footprint (DNP, bottom side). The sheet 7 note says so now.
* **Routing.** No free RP2040 pin had a clear escape any more, so three short routes were redone: DIR on inner 1 and SWDIO on inner 2 move aside, and DATA_PRESENT leaves GPIO23 through a via under the MCU and runs on inner 2. The RP2040 exposed pad keeps its inner 1 ground through a new via beside the pad. The two DATA_VBUS top tracks that fed the LED are removed, and the anode takes a short 3V3 route.
* **Inrush:** left as on WAGO in this update; fixed in Update 14.
* **Schematic.** Sheet 2 shows the new divider, sheet 3 labels GPIO23 as DATA_PRESENT, sheet 5 shows the anode on V3V3 with the new resistor values, and sheet 7's note is corrected (`artifacts/usb-detect-schematic-sheet-*-before-after.png`, quick renders).
* **Checks:** 68/68 nets connected, no clearance violation below 0.15 mm, no trace below 0.15 mm, native checks the same as 0.1.15 (4 vias in pads, 2 connector overhangs, 17 screw-keepout findings), 0 dangling traces, 0 unconnected ports, every drawn schematic group on one net. Inner 1 Gerber reads back identical to the board file. BOM and CPL match the board (92 placed parts; only test points and the DNP encoder parts are left out). The two new 0402s' courtyards overlap by 0.14 mm. Their pads are 0.36 mm apart, so this is fine for assembly.

## Update 12: NTC at the driver, leftover stubs removed

![NTC moved from the USB-C edge to beside the A4988](artifacts/ntc-at-driver-before-after.png)

* **TH_NTC beside U_DRV.** The thermistor moves from (3.47, 13.37) at the USB-C edge to (2.2, -12.0), 4.1 mm from the A4988's body edge. That is the closest free spot: the driver is surrounded by its own parts and vias on every side. Its ground pad joins the driver's ground copper and the inner GND plane, so it follows the driver's heat. R_NTC stays where it was; only the high-impedance TEMP_NTC line to GPIO29 is long, which is fine for a slow ADC reading.
* **Current sensing is unchanged:** R_IA and R_IB (1 kΩ) connect SENSE1/SENSE2 (the A4988 sense resistors) to GPIO26/GPIO27 with 10 nF to ground. Use I = V_ADC / 0.24 Ω for overcurrent and open-winding checks (not stall detection, see Update 13).
* **Stubs:** copper left behind by the removed INA240s, shunts and TMP102 is gone, including a dead-end TEMP_SCL route and its via, and four overhanging trace ends are trimmed back to their junctions.
* **Schematic cleaned up.** Sheet 7 no longer shows the INA240 wiring: R_IA/R_IB go from SENSE1/SENSE2 to the ADC, with updated notes. Sheet 5 shows the NTC divider (R_NTC, TH_NTC → TEMP_NTC) in place of the TMP102, and the AS5600 pull-ups are labelled TEMP_SDA/TEMP_SCL. Sheet 2 no longer shows the USB presence divider. 23 orphaned wires and labels removed. Sheet 1 now shows R_FB_TOP (47 kΩ) / R_FB_BOT (15 kΩ) and U_BUCK as AP63200WU-7, and its FB pin goes to BUCK_FB instead of being drawn onto V3V3 (a drawing error since the regulator change). Every drawn schematic group now carries exactly one net, every net pin is drawn, and source-trace names match the current parts. See `artifacts/schematic-sheet-7-before-after.png` and `artifacts/schematic-sheet-5-before-after.png` (quick renders).
* **Checks:** 67/67 nets connected, no clearance violation, native checks the same as 0.1.12 (4 vias in pads, 2 connector overhangs, 17 screw-keepout findings), 0 dangling traces, 0 unconnected ports. Inner 1 Gerber reads back identical. CPL updated for TH_NTC.

## Update 11: cost-down (INA240s, TMP102 and DATA_PRESENT removed)

![Before and after: current sensing and temperature](artifacts/cost-down-before-after.png)

* **Motor current from the A4988 sense resistors.** U_IA, U_IB (INA240A1PWR), their 50 mΩ shunts R_SHUNT_A/B and bypass caps C_IA/C_IB are removed; the motor outputs go straight to J_MOTOR. R_IA and R_IB (now 1 kΩ) feed SENSE1/SENSE2 (R_SA/R_SB, 0.24 Ω to ground) through the existing 10 nF caps into GPIO26/GPIO27. Firmware: I = V_ADC / 0.24 Ω (about 84 mV at 0.35 A). The reading is the chopper current while a winding is driven, without sign: good for overcurrent and open-winding checks, not for stall detection or precise phase current (see Update 13).
* **Temperature from a 10 kΩ NTC.** U_TEMP (TMP102) and C_TEMP are removed. R_NTC (10 kΩ, C25744) from 3V3 and TH_NTC (Murata NCP15XH103F03RC, 10 kΩ, B = 3380 K, C77131) to ground form a divider on GPIO29. They reuse the DATA_PRESENT divider footprints, (TH_NTC was later moved next to the driver, see Update 12). Firmware: R_ntc = 10 kΩ × V / (3.3 V − V); T = 1 / (1/298.15 + ln(R_ntc/10 kΩ)/3380) − 273.15.
* **DATA_PRESENT removed** (restored on GPIO23 in Update 13). GPIO29 is now the NTC input. Firmware should treat the DATA port as attached when USB enumerates. The I²C pull-ups R_TEMP_SDA/SCL stay for the do-not-place AS5600 footprint.
* **Flash:** U_FLASH stays GD25Q16EEIGR (C2986331). It is cheaper at LCSC than the W25Q16JVUXIQ that `@tscircuit/common`'s RP2040 uses, and the RP2040 has no internal flash, so it cannot be removed.
* **Parts removed:** 8 (2× INA240, 2× shunt, 3× 100 nF, TMP102). Changed: R_IA, R_IB, R_NTC, TH_NTC. BOM and CPL updated.
* **Checks:** 67/67 nets connected; exact geometric check finds no clearance violation; native `@tscircuit/checks` unchanged from 0.1.12 (4 vias in pads, 2 connector overhangs, 17 screw-keepout findings) with 0 unconnected ports, 0 dangling traces and 0 contiguity errors. Gerbers re-exported; inner 1 reads back identical.

## Ordering

JLCPCB settings for `fab/NEMA14-JST-Two-PCB-Holes-Gerbers.zip`:

| Setting | Value |
|---|---|
| Layers | 4 |
| Size | 31.4 × 31.4 mm |
| Thickness | 1.6 mm |
| Surface finish | ENIG (flat pads for the QFNs and the USB-C pins) |
| Via covering | **Epoxy filled & capped** (required, see below) |
| Min trace / space | 0.15 / 0.15 mm |
| Vias | 0.3 mm hole, 0.45 or 0.6 mm pad |
| Impedance control | not needed |
| Assembly | top side only; `fab/NEMA14-JST-Two-PCB-Holes-BOM.csv` and `fab/NEMA14-JST-Two-PCB-Holes-CPL.csv` |

* **Filled and capped vias are required.** Four vias are in pads: two thermal vias in U_DRV's exposed pad, one on U_DRV.STEP and one on J_PD.VBUS1. The STEP and VBUS pads have no room for an escape outside the pad. Without filling, solder wicks down these vias.
* **U_ENCODER is not placed.** It is not in the BOM or the CPL.
* **Check rotations in the JLCPCB preview**, especially J_PD, J_DATA, U_DRV, U_MCU, U_ESD and both diodes, before you confirm the order.
* **USB-C inrush (superseded by Update 14):** C_BULK (47 µF) sits directly on PD_VBUS, so about 57 µF is on the POWER port at plug-in, above the 10 µF Type-C limit before a PD contract. The tested NEMA14 WAGO board (`NEMA14_RP2040_V2`, `src/board.tsx`) uses the same arrangement and works, so it is unchanged. At bring-up, test with 3–4 different PD chargers; if one drops out at plug-in, add a PD_GOOD-gated P-FET in front of C_BULK in the next revision.
* **Screws:** the two Ø4.4 mm holes have outer-layer copper 2.95 mm from their centre (0.75 mm from the hole edge) under solder mask. Use nylon washers under metal screw heads.

## Update 10: order-ready

![Vias moved out of pads, before and after](artifacts/via-in-pad-fix-before-after.png)

* **Vias in pads 6 → 4.** The VM_SENSE via in R_VM_L.pin1 and the 3V3 via in C_IO42.pin1 move 0.54 mm and 0.20 mm out of their pads, joined by a short 0.15 mm trace. The other four need filled and capped vias (see Ordering).
* **C_BULK replaced.** EEEFT1V470AR (C193627) is out of stock at LCSC. It is now EFVM035ADA470M0554 (C22387982): 47 µF, 35 V, the same 5 mm can, 11,810 in stock. Its ripple rating is lower (48 mA at 120 Hz), which is fine at 0.35 A per phase next to the 100 nF C_VM.
* **Stock checked at LCSC** for every part that is not a JLCPCB basic resistor or capacitor. The tightest are L_BUCK (1,580), GD25Q16 (2,703), WW06PR240 (4,570) and TMP102 (5,326); all are enough for a prototype run.
* **Screw keepouts:** R_BOOT's bottom-layer trace is pulled further from the (−13, +13) hole. The rest of the copper inside the 3.2 mm keepouts is on inner layers or is from 0.1.4; see Ordering for the washer note.
* **Native `@tscircuit/checks`:** 0 unconnected ports, 0 dangling traces, 0 contiguity errors, 71/71 nets connected. The two USB-C connectors overhang the board edge by 0.72 mm by design. Gerbers re-exported; inner 1 reads back identical to the checkpoint.

## Update 9: POWER and DATA swapped to match the shop NEMA17

The NEMA17 sold on shop.tscircuit.com (`seveibar/nema17-usb-stepper`) has DATA on the left and POWER on the right when you look into the ports. This board had them the other way round, so a user moving between the two would plug the charger into DATA.

![Before and after, top and inner 1, USB edge at the bottom](artifacts/pwr-data-swap-before-after.png)

* **Swap:** J_DATA moves to x = −4.75 and J_PD to x = +9.35 (same y = 11.24, same 180° rotation). The bottom knockout labels POWER and DATA move with their connectors, and the J_PD/J_DATA rows in the CPL are swapped. BOM is unchanged.
* **Routing:** the eight connector nets (PD_VBUS, PD_CC1/2, DATA_VBUS, DATA_CC1/2, USB_DP/DM) and 14 nets in their path were ripped above y = 6.5 and rerouted with a 4-layer negotiated-congestion router. All 71 nets are connected; an exact geometric check finds no new clearance violation against the 0.1.9 checkpoint (0.15 mm copper, 0.2–0.25 mm to holes).
* **Inner 1 GND:** the plane was rebuilt around the new inner-1 tracks. Three groups of GND pads were cut off and are reconnected: C_IO1/C_DV50 (redundant V3V3 loop removed, LED_R rerouted), U_MCU pin 19 group (inner-2 stitch), C_ADC/C_VREG group (via to top GND). Plane area is 607 mm² (was 621 mm²), now in two large pieces of 489 and 103 mm² joined through vias rather than one 602 mm² piece.
* **Native `@tscircuit/checks`, against 0.1.9** (`artifacts/drc-checkpoint.json`):
  * vias in pads 7 → 6. R_REF_L (VREF) and U_ESD.DM2 (USB D−) are fixed. One new one: a PD_VBUS via at (7.06, 8.88) touches J_PD.VBUS1. It is the same net as the pad, but the paste can still wick, so ask for it filled and capped or check it at assembly.
  * screw-keepout findings 16 → 17: four tracks that crossed the (−13, +13) keepout no longer do (PD_CC1, PD_CC2, DATA_PRESENT, ENABLE_N); five now run 0.02–0.14 mm outside its edge (PD_CC1, PD_CC2, PD_VBUS, ENABLE_N, PD_GOOD).
  * port connection 1 → 0; dangling traces, contiguity and every other check unchanged at 0.
* **Enclosure:** the two openings in any NEMA14 cap swap too; the hole sizes and the 14.1 mm spacing are unchanged.
* **Gerbers** (`fab/NEMA14-JST-Two-PCB-Holes-Gerbers.zip`) are re-exported with circuit-json-to-gerber 0.0.119. The inner-1 regions read back from the Gerber match the plane in the checkpoint pixel for pixel.

## Update 8: DATA USB-C tab paste realigned
![DATA tab paste before and after](artifacts/usb-data-paste-before-after.png)

* **Problem:** when DATA moved 1.0 mm toward POWER (Update 3), its four shell-tab slots moved but their top paste openings (`pcb_solder_paste_20/22/24/26`) stayed at x = 6.025 and 14.675. Every opening sat 1.0 mm right of its slot. The two lower ones also overlapped the end of the DATA pad row.
* **Fix:** the four openings moved 1.0 mm left, to x = 5.025 and 13.675, in `artifacts/checkpoint-routed.circuit.json` and in `F_Paste.gbr` inside `fab/NEMA14-JST-Two-PCB-Holes-Gerbers.zip`. They now share each slot's centre, matching the drill file and the POWER connector. Size and shape are unchanged.
* **Gerbers regenerated.** The whole zip was re-exported from the checkpoint with circuit-json-to-gerber 0.0.119 (the version bundled in @tscircuit/cli 0.1.2420). Compared operation by operation, every copper, mask and paste layer matches the previous zip plus the paste fix, and the drill files list the same holes. Only the silkscreen layers change (next item). The BOM and CPL are unchanged. Every top paste opening now sits on a pad or slot, except U_DRV's split exposed-pad paste, which is intentional. `fab/gerber-readback.png` was not regenerated.
* **Bottom DATA knockout label realigned.** ![USB knockout labels before and after](artifacts/usb-knockout-labels-before-after.png) The DATA label (`pcb_silkscreen_text_102`) stayed at x = 10.35 after the connector moved to 9.35. It now sits at x = 9.35, and its knockout box in `B_SilkScreen.gbr` moved 1.0 mm left with it. POWER was already centred at −4.75.
* **POWER and DATA letters restored.** ![Bottom silkscreen before and after](artifacts/bottom-silkscreen-letters-before-after.png) The previous export wrote only each knockout's 0.5 × 1.2 mm background box (its text aperture had zero width), so the board would have printed two small bars. The regenerated `B_SilkScreen.gbr` draws both words, centred on their connectors at x = −4.75 and 9.35. The picture is seen from the top, so the bottom-side letters appear mirrored. Six small top-silkscreen strokes that had the same zero-width problem are also drawn now.
* **Still open: 5 signal vias in pads** (native `checkViasInPads`). VM_SENSE at (−4.66, 7.30) in R_VM_L pin 1, VREF at (3.29, 10.81) in R_REF_L pin 1, 3V3 at (6.72, −1.45) in C_IO42 pin 1, STEP at (−5.81, −13.16) in U_DRV STEP, and USB D− at (12.70, 7.61) in U_ESD DM2. The two U_DRV exposed-pad GND vias are intended thermal vias. Until these are moved, order with the vias filled and capped.

## Update 7: single-sided assembly
* R_FB_BOT (15 kΩ) moved to the top side, into R_STATUS_PD_B's former spot beside R_FB_TOP. Its ground pad joins the existing ground copper.
* R_STATUS_PD_B (10 kΩ LED_B pull-down) moved to (−6.50, −2.50) on top. Its ground pad sits on the existing GND trace to C_ENCODER, and LED_B is rerouted (9 mm, 2 vias).
* Every fitted part is now on the top side. The only bottom-side items are the bare test pads and the do-not-place encoder parts, as in 0.1.4.
* Checks: 71/71 nets, 0 copper closer than 0.15 mm, 0 pour problems. Native checks match 0.1.4 apart from the two waived vias-in-pads.

## Update 6: U_BUCK changed to the in-stock AP63200WU-7 with a feedback divider
* **U_BUCK:** AP63200WU-7 (JLCPCB C2071868, 16,015 in stock when checked). It is the adjustable 500 kHz version of the same TSOT-26 part, with the same pinout. AP63203WU-7 and AP63203QWU-7 both showed 0 at JLCPCB, and C780769 showed Out of Stock at LCSC.
* **Divider:** R_FB_TOP 47 kΩ (C25792, top, beside the regulator) and R_FB_BOT 15 kΩ (C25756, bottom side, under the input capacitor). Vout = 0.8 V × (1 + 47/15) = 3.31 V. The new net BUCK_FB connects U_BUCK FB, the junction of both resistors and one via. The inductor stays 4.7 µH, inside the datasheet's 2.2–10 µH range (the datasheet's 3.3 V example uses 6.8 µH).
* **Moves to make room:** R_STATUS_PD_B shifted up 0.35 mm. LED_B was rerouted (a new via beside R_STATUS_PD_B, plus a 10 mm inner-layer path). One SENSE2 bend was left unchanged.
* **Checks:** 71/71 nets connected, 0 copper closer than 0.15 mm, 0 inner1 pour problems. Native checks match 0.1.4 apart from the two waived vias-in-pads and one fewer port warning. The R_FB_TOP courtyard touches R_STATUS_PD_B's by 0.18 mm; the pad-to-pad gap is 0.32 mm.
* **Assembly:** at Update 6 R_FB_BOT was on the bottom side; see Update 7.

## Update 5: BOM changes (copper unchanged)
* **R_SA and R_SB:** changed from KOA SR731JTTDR240F (C186557) to Walsin WW06PR240FTL (JLCPCB C305327). Both are 240 mΩ, ±1%, 250 mW, 0603, so they fit the existing pads. JLCPCB lists C305327 as an Extended part. Its live stock was not checked.
* **U_BUCK:** kept as **AP63203WU-7 (C780769)**, to be pre-ordered at JLCPCB (both it and AP63203QWU-7 C5248536 show 0 assembly stock with about a 9-day pre-order; C780769 is cheaper and is the part 0.1.4 was designed with). Copper, nets and the 4.7 µH inductor are unchanged, and native checks are identical to Update 4. Two replacements were evaluated:
  * **AP63203QWU-7 (JLCPCB C5248536), chosen:** the automotive grade of the same fixed 3.3 V, 1.1 MHz part, in the same TSOT-26 pinout. It is a drop-in with no copper change, and the 4.7 µH inductor stays in range. Live stock was not checked.
  * **AP63200WU-7 (C2071868):** the adjustable 500 kHz version. It needs a divider from 3.3 V to FB (47 kΩ C25792 over 15 kΩ C25756 gives 0.8 × (1 + 47/15) = 3.31 V). The datasheet's 3.3 V design at 500 kHz uses 6.8 µH, against the 4.7 µH fitted, which gives about 1.1 A peak-to-peak ripple at 14.6 V in. **The divider does not fit as routed.** There is no free courtyard on top within 7.7 mm of FB. The only bottom-side spot is a pocket enclosed by PD_VBUS, QSPI_SS, B_MINUS and B_DRV_PLUS, with no legal via site for the 3.3 V side. Using that pocket would mean rerouting QSPI_SS or other nets.

## Update 4: fully routed checkpoint (`artifacts/checkpoint-routed.circuit.json`)
| Check | 0.1.4 | This checkpoint |
|---|---:|---:|
| Connected nets | 70/70 | **70/70** (GND included, through the inner1 pour) |
| Copper closer than 0.15 mm (all pads, holes, vias, traces, every layer) | 0 | **0** |
| inner1 pour clearance problems (0.155 mm to other nets) | – | **0** |
| Native `@tscircuit/checks` errors | 25 | 27 |
| Vias | 272 | 289 |
| Total trace length | 2109.6 mm | 2244.9 mm |

Native-check differences from 0.1.4 (`artifacts/drc-checkpoint.json` vs `artifacts/drc-baseline.json`):
* **checkViasInPads 5 → 7.** Two new vias still touch a same-net pad. The USB D− via at (12.70, 7.61) nicks U_ESD DM2 by 0.017 mm, and the VREF via at (3.29, 10.81) sits half inside R_REF_L pin1. A scan of ±1 mm around each found no via site that keeps 0.15 mm to every other net, so they stay open. Fix them by reworking the local routing, or have them filled and capped. Four other new vias-in-pads were moved off (`scripts/dogbone.py`, `scripts/relink.py`) or removed.
* **checkEachPcbPortConnectedToPcbTraces 2 → 1.** This is an improvement.
* Everything else matches 0.1.4: 16 traces in the screw keepouts, 2 components out of board, and 0 same-net via-spacing errors (5 overlapping vias were merged). There are 0 dangling traces (5 orphan stubs and the orphan A_MINUS via 237 were removed).

Trace length grew on a few nets. BUZZER_GATE went from 20 to 82 mm (a slow MOSFET gate, so this is electrically harmless but untidy). I_B_RAW grew by 15 mm and PD_GOOD by 13 mm. USB D− is 20.1 mm against 8.6 mm for D+: an 11.5 mm skew, which is about 70 ps. That is far inside USB full-speed timing, but it has not been signal-checked.

## Update 3: R_PG changed to 0402, DATA shifted −1.0 mm (current checkpoint)
* **R_PG footprint:** changed from 0603 (C25804) to 0402 (C25744, 10 kΩ ±1%, JLCPCB Basic). The same part is already used nine times on this board. Its live stock was not checked.
* **Port geometry:** DATA centre at x = +9.35. The centres are 14.10 mm apart, which leaves a 3.60 mm nominal gap between two 10.5 mm plugs. The port pair is 2.30 mm off the board centre, down from 2.80 mm.
* **Placement:** C_IO10, R_REF_L and R_STATUS_PD_R are stacked in the inter-port column at x = 3.47. R_BUZZER_PD, R_PG and R_USB_SENSE_L sit in the +X strip at x = 15.13.
* **Checkpoint at that time:** no new copper below 0.15 mm. **Five signal nets are still split:** LED_B, DATA_CC1, DATA_VBUS, I_B_RAW and DATA_PRESENT. The J_DATA shell GND also stays split until inner1 is re-poured.
* **Why they are still split:** the DATA pad row now sits 0.52 mm above the RP2040 top pin row. The only via sites left for LED_B lie under original pass-through copper (QSPI_SD2 and STEP on inner2, BUZZER_SINK on the bottom layer). Letting the router rip that copper disturbed QSPI_SS and LED_G, and they could not be restored, so that attempt was discarded.

## Copper status (update 2)
* `artifacts/wip-not-routed.circuit.json` has **0 new copper closer than 0.15 mm**, measured against every pad, hole, via and trace.
* **6 signal nets are still split:** DATA_CC1, USB_DM, LED_R, ENABLE_N, A_MINUS and BUZZER_GATE. The J_DATA shell GND is also still split until inner1 is re-poured.
* USB D+ is placed by hand: DP1 and DP2 join through a 0.17 mm jumper in the 0.48 mm channel under the pad row, then run straight to U_ESD DP2.
* The remaining connections go through `rr.py`, a grid router with exact clearance and priority-based rip-up. It no longer converges: the RP2040 top-row escapes, the inter-port column and the DATA pad row compete for the same few via sites with 0.45/0.3 mm vias and the 0.15 mm rule.

## Copper status (first checkpoint)
* 83 mm of conflicting copper was ripped up, the three internal J_DATA jumpers were moved with the connector, and five GND fanout vias were placed by hand. None is a via-in-pad.
* All other reconnection is routed with the installed `@tscircuit/capacity-autorouter` 0.0.1012 (`scripts/route_seq.mjs`): one connection at a time, inside a cropped window, with each finished route fed back in as an obstacle.
* In `artifacts/wip-not-routed.circuit.json`, **9 nets are still split** (DATA_CC1, DATA_VBUS, V3V3, DATA_PRESENT, LED_R, LED_B, VREF, BUZZER_GATE, plus the J_DATA GND shell until inner1 is re-poured). There are **51 clearances below 0.15 mm**, including a USB D+ trace that overlaps a D− pad by 0.008 mm. The router holds about 0.12 mm at its nominal margin, so the next pass uses a 0.19 mm margin and needs hand clean-up.
* The hardest area is the RP2040 top pin row: DATA's GND2 and VBUS1 pads now sit 0.52 mm above it. The PD_GOOD, STEP, LED_B and TEMP_SCL escapes go through a cleared pocket (x 2.3–5.6, y 7.5–8.5), which forces short reroutes of TEMP_SDA, ENABLE_N and I_B_RAW.
* `scripts/pour_edit.mjs` re-pours inner1 GND locally: 0.2 mm around other-net copper, 0.25 mm around holes, 0.245 mm edge setback, and islands are kept only if a GND via anchors them. It has been tested but is not yet applied to the checkpoint.

## Open before any release
1. Two new vias-in-pads (USB D− at U_ESD, VREF at R_REF_L): reroute them, or specify filled and capped vias.
2. A review of the long reroutes (BUZZER_GATE, I_B_RAW, PD_GOOD, USB D−) and of the D+/D− reference plane over the re-poured inner1.
3. Enclosure: the DATA opening must move 1.0 mm toward POWER, and the web between the openings loses 1.0 mm. Not yet checked against the two-piece STEP.
4. The two JST electrical fixes (via-in-pad removal, controlled 47 µF reservoir charging after 15 V PD), plus startup, inrush, handover, backfeed and thermal simulations and the JLCPCB stock check for 50–100 units.
5. KiCad DRC and an independent Gerber/drill readback of the same build, then tscircuit PCB and 3D viewer checks. KiCad is not available in the environment that produced this checkpoint.

## Reproduce
Python 3 (matplotlib only) and Bun with the tscircuit packages listed above. In order: `build_v2.py` (placement), then `rip.py`, `fanout.py`, `prune.py`, `pocket.py`, `srj.py`, `route_seq.mjs`, `merge.py`, `pour_edit.mjs`, and finally `drc.mjs`. Paths in the scripts point at the working directory used for this checkpoint.
