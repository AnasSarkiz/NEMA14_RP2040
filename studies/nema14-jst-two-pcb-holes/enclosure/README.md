# Case for the NEMA14 JST board (RP2040, square corners)

For `nema14-jst` v0.1.29: 31.4 × 31.4 mm, square corners, two Ø4.4 mm holes. **Case version 4. Checked in CAD and sliced for a 0.6 mm nozzle, not printed yet.**

* Outside is exactly the motor's 35 × 35 mm face with its 2.6 mm corner cuts. Nothing sticks out.
* **Closed, full corners (since version 2).** The base is a tray: its wall goes up to the board's top, the board drops in, and the lid covers only what is above it. Version 1's lid slid down over the board and needed a notch at every corner.
* The board's square tips end 0.71 mm inside the motor's cut corners. That leaves a 0.15 mm gap and a 0.56 mm wall at the tip; beside the tip the wall gets thicker. Every sliced layer is closed there.
* The lid stops on the board; its rim stays 0.18 mm above the base, so boards 1.44-1.76 mm thick are all clamped. Three tongues on the lid keep both outsides in line.
* The wall below the USB-C ports is closed too.
* **Four bolts, all through the spacer (base) into the motor (new in version 3):**
  * long, 2 × M3 × 35 at (13, −13) and (−13, 13): lid + board + spacer + motor
  * short, 2 × M3 × 25 **button head (ISO 7380, 5.7 × 1.65 mm)** at (13, 13) and (−13, −13): spacer + motor. Heads sink into the spacer under the board
  * they replace all 4 motor screws; the long ones reach 24.6 mm into the motor, the short ones 23.8 mm
  * a USB-C leg is soldered in the board right above the bolt at (13, 13). The leg itself ends inside the board (0.85 mm long, board 1.6 mm), so only its solder joint can stand out below. A button head stays 1.5 mm below the board, a 3 mm socket head would leave only 0.2 mm. The whole case is 14 mm tall
* The USB-C mouths are 1.4 mm behind the case face (0.9 mm deeper than on the CH32X035 board), so the face is set back 1.0 mm round them.
* Not checked: a real print, real cables, the motor's rear screw thread.

| File | Use |
|---|---|
| `print/NEMA14-JST-v4-fit-test-P2S-0.6mm.3mf` | Bambu Studio project: dummy board, lid, base, 4 test pins, P2S with a 0.6 mm nozzle |
| `print/NEMA14-JST-v4-lid`, `-v4-base`, `-v4-test-pins`, `-board-dummy` | STL and STEP |
| `case.py`, `check.py`, `triple_check.py`, `dummy.py`, `pins.py` | The case, its checks (the second one tests the STL files against the real part meshes), the dummy board, the test pins |
| `bodies.py` → `bodies.json` | Part sizes from the manufacturers' 3D models |
