# NEMA14 JST (prototype)

RP2040 + A4988 stepper controller for NEMA14 motors. 31.4 × 31.4 mm, 4 layers, all parts on the top side.

**Not yet hardware-tested.** Build a few boards first.

[Source, Gerbers, BOM and CPL](https://github.com/AnasSarkiz/NEMA14_RP2040/tree/feature/nema14-jst-two-pcb-holes-usb-symmetry/studies/nema14-jst-two-pcb-holes)

## Overview

* **Two USB-C ports, 12.85 mm centre to centre** (NEMA-series standard):
  * **POWER (J_PD):** USB-PD sink through the CH224A. 9 V at power-up; firmware can select 5, 9, 12, 15 or 20 V.
  * **DATA (J_DATA):** USB to the RP2040, with USBLC6-2 ESD protection.
* **Driver:** A4988 on a 4-pin JST-SH motor connector (J_MOTOR).
* **MCU:** RP2040 with 2 MB BY25Q16ES flash and a 12 MHz crystal.
* **Logic supply:** AP63200 buck to 3.3 V.
* **Protection:** SMF22A TVS on VBUS. The 47 µF bulk capacitor is switched in by a P-FET (Q_BULK) only after a 9–20 V PD contract, which keeps inrush low when you plug in.
* **Feedback:**
  * Motor current is read from the A4988 sense resistors (0.24 Ω, I = V / 0.24 Ω). It can flag overcurrent or an open winding; it does not detect stalls.
  * Driver temperature comes from a 10 kΩ NTC next to the A4988.
  * VM_SENSE reads the motor supply.
* **Other:** RGB status LED (works from the POWER port alone) and a buzzer.
* **Encoder:** the AS5600 (U_ENCODER) footprint is on the bottom side and is not placed.

## In the viewer

* **3D:** the board inside its printed case on the motor. Use the explode control to look inside.
* **System:** block diagram of power, control and current sensing. Every block is linked to its parts on the board.
* **Drawing:** six sheets: assembly, exploded view, how to assemble, printed parts, board, wiring.
* `enclosure.circuit.tsx` is the same assembly as a second build.

## Case and bolts

3D-printed spacer and lid, 35 × 35 × 14 mm, exactly the motor's shape with closed corners. Black, with the same soft corners and bevels as the shop's NEMA17, and a flat top without vents for the UV print. **Checked in CAD, not printed yet.**
[STL, STEP and Bambu Studio files](https://github.com/AnasSarkiz/NEMA14_RP2040/tree/feature/nema14-jst-two-pcb-holes-usb-symmetry/studies/nema14-jst-two-pcb-holes/enclosure)

| Bolts | Go through |
|---|---|
| 2 × M3 × 35 socket head (DIN 912), black | lid, board, spacer, motor |
| 2 × M3 × 25 **button head** (ISO 7380), black | spacer, motor; heads sit under the board |

They replace the motor's 4 rear screws (StepperOnline 14HM11-0404S, 28.2 mm). Measure one of those screws before buying: it must be M3.

## RP2040 pin map

| GPIO | Function | Notes |
|---|---|---|
| 2 | LED_G | RGB status LED (common anode on 3V3) |
| 4 | I2C_SDA | CH224A PD controller (0x22/0x23) |
| 5 | I2C_SCL | |
| 6 | STEP | A4988 |
| 7 | DIR | A4988 |
| 8 | ENABLE_N | A4988, pulled high (driver off) |
| 9 | SLEEP | A4988 |
| 10 | PD_GOOD | CH224A PG, low = PD contract OK |
| **11** | **LED_B** | **moved from GPIO3 in 0.1.20** |
| 16 | BUZZER_PWM | Buzzer |
| 23 | DATA_PRESENT | High = DATA cable plugged in |
| 25 | LED_R | RGB status LED |
| 26 | I_A_ADC | Coil A current |
| 27 | I_B_ADC | Coil B current |
| 28 | VM_SENSE | Motor supply (switched rail) |
| 29 | TEMP_NTC | Driver temperature (10 kΩ NTC / 10 kΩ) |

GPIO 0, 1, 3, 12–15, 17–22 and 24 are unused.

## Firmware notes

* **PD voltage:** write CH224A register 0x0A with 0/1/2/3/4 for 5/9/12/15/20 V. The CH224A supports single-byte reads and writes only.
* **Enable sequence:** enable the driver only after VM_SENSE shows the selected voltage, because the bulk capacitor is switched in after the PD contract.

## Ordering (JLCPCB)

* 4 layers, 1.6 mm, ENIG, **epoxy-filled and capped vias**, top-side assembly.
* Don't place U_ENCODER.
* In the preview, check the orientation of Q_BULK, D_TVS, both zeners (D_BULK_CLAMP, D_BULK_Z) and U_BUCK.
* Check stock on the day you order, especially BZX884-B6V8 (C551212) and BZX884-B5V6 (C456143).

## Test on the first boards

* Heat: run 0.35 A at 15 V for 30 minutes in the closed case and measure the driver (TEMP_NTC).
* Inrush: measure the USB-C current at plug-in and after selecting 9, 15 and 20 V. Check that Q_BULK stays cool.
* Surge headroom: the SMF22A can clamp up to 35.5 V. That is above Q_BULK's 30 V rating and close to the A4988's 35 V limit.

## Changelog

### 0.1.33
* Case only: the 5 vents are gone, so the top is flat for the UV print, as on the shop's NEMA17. **The board is unchanged.**

### 0.1.32
* Case only: black lid, spacer and bolts, soft corner cuts and beveled bolt pockets, the same as the shop's NEMA17. **The board is unchanged.**

### 0.1.31
* Same as 0.1.30, with smaller 3D and circuit files: two files of 0.1.30 were too big to upload.

### 0.1.30
* Added the printed case with motor and bolts in 3D, the system block diagram and six drawing sheets.
* **The board is the same as 0.1.29:** copper, parts, positions, Gerbers, BOM and CPL are unchanged.
* 3D view: both USB-C models moved 0.40 mm back, so their legs sit in their slots.
* The value label of R_PD_CFG said 56 kΩ in the part data; the fitted part always was 6.8 kΩ.

### 0.1.29
* R_PG moved clear of the CH224A body (0.05 mm → 0.55 mm) and C_IO10 moved away from D_TVS (0.105 mm → 0.305 mm).
* BOOT pads rebuilt for a pogo-pin jig: two 1.1 mm pads on the bottom at 2.54 mm pitch, labelled BOOT and GND. Short them while plugging in DATA USB to enter the USB bootloader.

### 0.1.28
* Flash priced from JLCPCB: U_FLASH W25Q16JVUXIQ (JLCPCB $0.92) → BOYAMICRO BY25Q16ESMIG(R) (C50176342, ~$0.11). Same 2 MB, same USON-8 2×3 footprint; copper unchanged.

### 0.1.27
* Cheaper buck inductor: L_BUCK SRN4018-4R7M (C780206, $0.31) → FNR4018S4R7MT (C167806, ~$0.045). Same 4×4 mm footprint; copper unchanged.

### 0.1.26
* Cheaper QSPI flash: U_FLASH GD25Q16EEIGR (C2986331, ~$0.90) → Winbond W25Q16JVUXIQ (C2843335, ~$0.22). Same USON-8 2×3 mm footprint and pinout; copper unchanged.

### 0.1.25
* R_STATUS_PD_R and R_BUZZER_PD moved in from the right-hand board edge (pads 0.30 mm → 0.88 / 0.68 mm from the edge).

### 0.1.24
* POWER USB-C shield-leg solder paste moved 1.25 mm onto the legs (it was left behind when J_PD moved for the 12.85 mm spacing).
* C_IO10 moved clear of the D_TVS body (LED_B via nudged 0.1 mm).
* Source/Gerber/BOM/CPL link now points at the live branch, not an old commit.

### 0.1.23
* USB-C PD now starts at 9 V instead of 15 V (R_PD_CFG 56 kΩ → 6.8 kΩ, C25917). Firmware still selects 5–20 V over I2C.
* Firmware interlock: keep SLEEP (GPIO9) low until PD_GOOD (GPIO10) reads low. R_SLEEP holds the driver asleep until then.

### 0.1.22
* Review fixes: PD_VBUS and STEP rerouted out of the motor-screw keepout; schematic "not connected" crosses corrected (GPIO3 unused, GPIO11 and GPIO23 connected).

### 0.1.21
* 3D view fix: seven parts in the inrush and DATA-detect circuits no longer float off the board. Nothing else changed.

### 0.1.20
* USB-C ports set to 12.85 mm centre to centre. POWER moved 1.25 mm toward DATA, so the enclosure's POWER opening moves with it.
* **Firmware: LED_B is now GPIO11 (was GPIO3).**
* D_BUZZER (buzzer flyback diode) moved next to the buzzer. R_PG moved next to the CH224A. C_IO10 and D_PWR nudged.

### 0.1.19
* D_BULK_CLAMP moved off the buzzer body.
* Both inrush zeners swapped to in-stock parts: BZX884-B6V8 (C551212) and BZX884-B5V6 (C456143).
* Silkscreen trimmed off all exposed pads.

### 0.1.17
* Inrush fix: Q_BULK switches the 47 µF bulk capacitor in after a 9–20 V PD contract. About 11 µF is on VBUS at plug-in, down from about 58 µF.
* Firmware-selectable PD voltage through the CH224A on I2C. TVS changed to SMF22A.

### 0.1.16
* DATA_PRESENT added back on GPIO23 (5.1 kΩ / 5.1 kΩ divider from DATA_VBUS).
* RGB LED anode moved to 3V3. R 470 Ω, G/B 100 Ω.

### 0.1.15
* The NTC sits beside the A4988 on the driver's ground copper, so it reads the driver's temperature.

### 0.1.12 (cost-down)
* Current sensing moved to the A4988 sense resistors (1 kΩ / 10 nF into GPIO26/27). The INA240s and shunts are removed.
* NTC temperature sensing replaces the TMP102.

### 0.1.9
* POWER and DATA USB-C swapped to match the shop NEMA17.
