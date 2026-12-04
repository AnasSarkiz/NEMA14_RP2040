# NEMA14 JST flat-top enclosure

![Matched front, lifted LED-side and crown views of the catalog parts and the NEMA14 JST adaptation](flat-top-comparison.png)

The reference is the Motorcontrol Assets flat-top enclosure for controller PCB 1.0.58. PR #57 introduced the spacer tray and flat cover. PR #58 added the side LED notches to the cover. The published pair is **cover r2 and spacer r1**. Its crown is plain, with four recessed screw pockets and two LED sight holes. The separate sticker-pocket cover belongs to another asset family. The comparison uses the downloaded production STLs at their authored millimeter scale. All four public STEP and STL hashes match the catalog. [Assets page](https://motorcontrol.tscircuit.com/assets.html#nema17-flat-top-enclosure-heading) · [Catalog and hashes](motorcontrol-reference.json) · [CAD generator](https://github.com/tscircuit/motorcontrol/blob/fe8f01666f6c2f13088f0247035ae590d1aa1639/mechanical/nema17-flat-top-enclosure/build-cad.py) · [Assembly and sections](https://github.com/tscircuit/motorcontrol/tree/fe8f01666f6c2f13088f0247035ae590d1aa1639/docs/nema17-flat-top-enclosure)

| Feature | Published NEMA17 | NEMA14 JST |
|---|---|---|
| Assembled case, mm | 45.30 × 45.32 × 12.30 | 35.00 × 35.00 × 15.80 |
| Tray and cover split | At PCB top, 0.20 mm seam | At PCB top Z7.90, 0.20 mm seam. Local split at Z6.45 leaves 1.10 mm under the JST throat |
| Edge and roof | Rounded octagonal corners, 0.50 mm crown chamfer and 0.30 mm bottom chamfer | Same edge treatment, with narrower corner flats beside the square PCB. Nominal 1.5 mm walls, 0.30 mm PCB side gap and 1.6 mm roof |
| Registration and clamping | Four corner screw positions | Three full-wall keys engage 0.80 mm, with 0.20 mm end clearance. Two short screws hold the tray. Two long screws clamp the crown through rigid sleeves at the two PCB holes. Heads sit 0.35 mm below the crown |
| Optical features | Two top sight holes and two side notches | Ø1.50 mm above both actual LEDs, plus a 3.0 mm power LED notch on −X. The square ts logo remains on the PCB underside |
| Ports | Double USB on +Y, larger JST PH on +X | C165948 dual USB on +Y. Plain SHR-04V-S service throat on +X is 5.8 × 3.6 mm, widening locally to 7.4 mm for the tool |

Both parts use open side relief at the USB seam, so the cover can lower over the shells. The 1.70 mm center web, tray land and rear PCB stop react panel loads. The outer USB is close to the +X corner. Its overmold relief opens at that end, leaving a return behind the plug plane and continuous rails above and below. Rigidity and fatigue under repeated cable loads need a bench check. The tallest fitted body is C_BULK with 0.799 mm nominal roof clearance. The encoder relief and bench receiver carry over. Only the motor’s shaft-face M3 pattern is verified.

**Light paths.** Top axes follow the fitted body centers, D_PWR (−14.058, −9.088) and D_STATUS (−8.376, +4.383) mm. Rays were cast through the supplier triangle meshes at 0.03 mm below the top of each package. D_PWR has a clear lateral path. The first hit beyond the D_STATUS package is U_PD, 1.096 mm away, so the RGB indicator uses its roof opening. Brightness and off-axis visibility require the populated board.

**Fit and print checks.** Five solid intersections were empty: assembled shells against PCB and fitted envelopes, vertical cover approach, tray against cover, simultaneous USB insertion and the closed-case JST housing/tool/cable sweep. A 0.512 mm³ deliberate overlap exercised the check. USB bodies remain proxies, with 2.40 mm between two 12.7 mm plugs. The limiting computed JST margin is **0.059 mm**. Check the actual housings, tooling, print shrinkage and extraction force on the coupon. [Collision results](solid-checks.json) · [Dimensional and layer results](flat-checks.json) · [Wall coupon](wall-coupon.stl)

Print the tray with its floor down and the cover with its crown down. The STLs retain assembly coordinates. A nominal 0.20 mm layer screen at 45° found zero detached islands for either part and no overhang beyond the screen on the tray. On the cover, the screw-pocket shoulders reach 1.25 mm beyond the preceding layer and the JST opening reaches 2.83 mm at its closing bridge. Review those spans with the intended nozzle, material and bridge settings. Select local removable support if the printer’s bridge coupon warrants it. Support scars in the small JST throat can consume the clearance.

**Files.** [Cover STL](flat-cover.stl) · [Spacer tray STL](spacer-tray.stl) · [Parametric enclosure](flat-shell.scad) · [Fastened native assembly](assembly.circuit.json). The PCB source and native board match the prior PR head byte-for-byte. Its two local traces, zero vias and two 0.72 mm USB courtyard findings remain open.

Run `bun run compact:check` in the JST project. For the mechanical checks, install OpenSCAD and the Python packages in `requirements-flat.txt` in an isolated environment, then run `bun run compact:cad`. To reproduce the comparison run `python3 mechanical/compact/flat-comparison.py /path/to/reference-cache`. The cache holds the original CAD downloads.
