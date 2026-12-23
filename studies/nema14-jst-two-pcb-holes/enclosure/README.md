# Case for the NEMA14 JST board (RP2040, square corners)

For `nema14-jst` v0.1.29: 31.4 × 31.4 mm, square corners, two Ø4.4 mm holes. **Case version 3. Checked in CAD and sliced for a 0.6 mm nozzle, not printed yet.**

* Outside is exactly the motor's 35 × 35 mm face with its 2.6 mm corner cuts. Nothing sticks out.
* **Closed, full corners (since version 2).** The base is a tray: its wall goes up to the board's top, the board drops in, and the lid covers only what is above it. Version 1's lid slid down over the board and needed a notch at every corner.
* The board's square tips end 0.71 mm inside the motor's cut corners. That leaves a 0.15 mm gap and a 0.56 mm wall at the tip; beside the tip the wall gets thicker. Every sliced layer is closed there.
* The lid stops on the board; its rim stays 0.18 mm above the base, so boards 1.44-1.76 mm thick are all clamped. Three tongues on the lid keep both outsides in line.
* The wall below the USB-C ports is closed too.
* **Four bolts, all through the spacer (base) into the motor (new in version 3):**
  * long, 2 × M3 × 35 at (13, −13) and (−13, 13): lid + board + spacer + motor
  * short, 2 × M3 × 25 at (13, 13) and (−13, −13): spacer + motor. Heads (at most 5.5 × 3 mm) sink into the spacer under the board
  * they replace all 4 motor screws; the long ones reach 24.6 mm into the motor, the short ones 23.8 mm
  * a USB-C leg pokes 0.85 mm through the board above the bolt at (13, 13), so the spacer carries the board at 5.4 mm (1 mm more than before); 0.2 mm stays free with 1.0 mm of leg and solder. The whole case is 15 mm tall
* The USB-C mouths are 1.4 mm behind the case face (0.9 mm deeper than on the CH32X035 board), so the face is set back 1.0 mm round them.
* Not checked: a real print, real cables, the motor's rear screw thread.

| File | Use |
|---|---|
| `print/NEMA14-JST-v3-fit-test-P2S-0.6mm.3mf` | Bambu Studio project: dummy board, lid, base, 4 test pins, P2S with a 0.6 mm nozzle |
| `print/NEMA14-JST-v3-lid`, `-v3-base`, `-v3-test-pins`, `-board-dummy` | STL and STEP |
| `case.py`, `check.py`, `dummy.py`, `pins.py` | The case, its checks, the dummy board, the test pins |
| `bodies.py` → `bodies.json` | Part sizes from the manufacturers' 3D models |
