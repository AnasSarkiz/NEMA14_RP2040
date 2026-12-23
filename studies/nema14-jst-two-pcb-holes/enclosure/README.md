# Case for the NEMA14 JST board (RP2040, square corners)

For `nema14-jst` v0.1.29: 31.4 × 31.4 mm, square corners, two Ø4.4 mm holes. **Checked in CAD and sliced, not printed yet.**

* Outside is exactly the motor's 35 × 35 mm face with its 2.6 mm corner cuts. Nothing sticks out.
* The board's corner tips end 0.71 mm inside the motor's cut corners. That is too thin for a wall, so the lid is notched there at board height; the tips show but stay inside.
* 2 × M3 × 35 bolts at (13, −13) and (−13, 13). The motor keeps its other two screws; the base has 6.8 mm holes over their heads (heads up to 4.4 mm tall).
* The USB-C mouths are 1.4 mm behind the case face (0.9 mm deeper than on the CH32X035 board), so the face is set back 1.0 mm round them.
* Not checked: a real print, real cables, the motor's rear screw thread and head height.

| File | Use |
|---|---|
| `print/NEMA14-JST-fit-test-P2S-0.6mm.3mf` | Bambu Studio project: dummy board, lid, base, 2 test pins, P2S with a 0.6 mm nozzle |
| `print/NEMA14-JST-lid`, `-base`, `-board-dummy`, `-test-pins` | STL and STEP |
| `case.py`, `check.py`, `dummy.py` | The case, its checks, the dummy board |
| `bodies.py` → `bodies.json` | Part sizes from the manufacturers' 3D models |
