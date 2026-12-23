# Case for the NEMA14 JST board (RP2040, square corners)

For `nema14-jst` v0.1.29: 31.4 × 31.4 mm, square corners, two Ø4.4 mm holes. **Case version 2. Checked in CAD and sliced for a 0.6 mm nozzle, not printed yet.**

* Outside is exactly the motor's 35 × 35 mm face with its 2.6 mm corner cuts. Nothing sticks out.
* **Closed, full corners (new in version 2).** The base is a tray: its wall goes up to the board's top, the board drops in, and the lid covers only what is above it. Version 1's lid slid down over the board and needed a notch at every corner.
* The board's square tips end 0.71 mm inside the motor's cut corners. That leaves a 0.15 mm gap and a 0.56 mm wall at the tip; beside the tip the wall gets thicker. Every sliced layer is closed there.
* The lid stops on the board; its rim stays 0.18 mm above the base, so boards 1.44-1.76 mm thick are all clamped. Three tongues on the lid keep both outsides in line.
* The wall below the USB-C ports is closed too.
* 2 × M3 × 35 bolts at (13, −13) and (−13, 13). The motor keeps its other two screws; the base has 6.8 mm blind holes over their heads (heads up to 3.5 mm tall).
* The USB-C mouths are 1.4 mm behind the case face (0.9 mm deeper than on the CH32X035 board), so the face is set back 1.0 mm round them.
* Not checked: a real print, real cables, the motor's rear screw thread and head height.

| File | Use |
|---|---|
| `print/NEMA14-JST-v2-fit-test-P2S-0.6mm.3mf` | Bambu Studio project: dummy board, lid, base, 2 test pins, P2S with a 0.6 mm nozzle |
| `print/NEMA14-JST-v2-lid`, `-v2-base`, `-board-dummy`, `-test-pins` | STL and STEP |
| `case.py`, `check.py`, `dummy.py` | The case, its checks, the dummy board |
| `bodies.py` → `bodies.json` | Part sizes from the manufacturers' 3D models |
