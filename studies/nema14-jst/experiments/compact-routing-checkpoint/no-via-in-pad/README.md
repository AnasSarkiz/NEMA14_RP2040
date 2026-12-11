# NEMA14 JST via relocation study

The control is the 70-net board at `a5533f09172f4f128b7d55909fe44b3d01db7778`. Five top openings intersect through drills. The two GND drills are entirely inside the A4988 exposed land. Its stencil windows already clear both. Three separate signal bores intersect top paste. No via relocation qualified for promotion.

| Via | Net | Native center, mm | Existing condition |
| --- | --- | --- | --- |
| 187 | GND | −3.5670, −12.3889 | Driver EP. Entire bore is inside its copper, with 0.191 mm minimum margin |
| 192 | GND | −4.3920, −10.4199 | Driver EP. Entire bore is inside its copper, with 0.740 mm minimum margin |
| 128 | VM_SENSE | -4.66264, 7.30448 | Top paste intersects bore near R_VM_L |
| 261 | V3V3 | 6.72467, -1.44592 | Top paste intersects bore near C_IO42 |
| 270 | STEP | −5.8125, −13.1625 | Top paste intersects bore at the driver breakout |

![Driver footprint, thermal pad and allowed via-center region](driver.svg)

The gold rectangle is the exposed pad. Blue circles show the existing 0.60 mm via lands. Green shows the region reachable from the center by the centerline of a 0.60 mm trace under the most favorable external placement and routing. Brown polygons are the driver's own non-ground lands.

## Driver geometry

The screen removes every foreign obstacle except the driver's own non-ground lands, retains their native polygons, and adds 0.150 mm clearance plus half the candidate trace width. At the required 0.60 mm width the free region containing the EP is enclosed. Even its farthest point is only 0.27753 mm beyond the EP. A full 0.60 mm via land needs at least 0.300 mm before any allowance for the mask. Consequently, moving parts around this package or rotating the entire package cannot yield an external full-land via reached by the existing single 0.60 mm path. The maximum single-path width that clears the pin ring is about 0.42075 mm. The control's 0.30 mm drills and the shunt return limits remain in effect.

Reproduce the continuous geometric test from the study root with `python experiments/compact-routing-checkpoint/no-via-in-pad/check-driver.py BOARD`. It checks the exact input digest and measures the reachable polygon without grid sampling. Use `--svg OUTPUT.svg` for the diagram.

A redesign could investigate multiple separate top-side paths into an external bank of ground vias or an alternative qualified package/driver footprint. Neither is an equivalent substitution on present evidence. Parallel necks need current-sharing and return-inductance analysis, undisturbed Kelvin pickup, and thermal comparison under representative motor load. Off-pad barrels also lose the original direct through-board thermal path. Any new footprint needs its recommended land/stencil and a new placement, BOM and routing review. Reducing the land or cutting the stencil cannot demonstrate a wider electrical corridor.

## Independent signal breakout screen

A 0.025 mm placement grid spanning ±4.5 mm around each bore kept fixed lands, holes and keepouts while reopening foreign tracks. Via centers were screened against the union of the actual top and bottom mask/paste openings, with the entire via land and 0.075 mm sensitivity allowance outside those openings. These counts are geometric search opportunities and do not qualify a routed board.

| Net | Centers reachable on both affected layers after removing foreign tracks | Bounded trial |
| --- | ---: | --- |
| VM_SENSE | 1,002 | No candidate in the sampled nearest set could use straight links on both layers with fixed pads |
| V3V3 | 3,001 | A 1.652 mm move to (7.99967, −0.39592) conflicts with VM_SENSE trace 340. A coordinated search for its 0.16 mm top detour on a 0.035 mm grid within 1.8 mm of the old span found none |
| STEP | 3,730 | No sampled straight-link pair cleared the fixed pads. This route also shares the driver escape region with VREF |

R_VM_L and C_IO42 were screened independently at four orientations and 0.1 mm translation steps over a local 2.3 mm Manhattan radius. With neighboring copper and courtyards fixed and a direct opposite-pin reconnect, neither yielded an accepted escape with its original via or the eight sampled 0.1 mm barrel offsets. A broader coordinated reroute remains possible. No candidate plane refill, downstream net closure or thermal pass follows from these screens. The published mask and stencil remain the control.

## Separate power-input decision

Both J_PD VBUS pins feed the A4988 supply directly at attach. C_BULK (47 µF), C_VM (0.1 µF) and C_PD (1 µF through the fitted 0 Ω R_PD) present 48.1 µF nominal directly to that rail. D_PD can also charge the 10 µF C_BUCK_IN when LOGIC_IN is initially discharged. Precharge from the data connector changes this contribution. C_VCP is between the charge-pump node and motor supply. The two 22 µF output capacitors are behind the buck converter. Neither group is a direct VBUS-to-ground capacitor. Current at attach and the behavior on different sources have not been measured.

The fitted CH224A has CFG1 connected to ground through 56 kΩ. CFG2 and CFG3 are open. This requests 15 V. PG has a 10 kΩ pull-up to 3.3 V and feeds RP2040 GPIO10. No series motor power switch is present. [WCH CH224A datasheet, table 5-1](https://done.land/assets/files/ch224aq_datasheet.pdf)

For a candidate redesign, keep the PD controller, required local bypass and connector-side protection on raw VBUS. Use a rated high-side stage with controlled slew/current limit and reverse-current behavior appropriate for motor regeneration. Keep the 47 µF motor bulk, local bypass, charge-pump supply reference and both VBB pins together on the switched motor side. Treat the diode-fed logic input as a separate attach-load budget on both USB ports. Verify default-off behavior, accepted voltage and current, PG behavior on fallback and detach, ramp/inrush, simultaneous ports, regeneration and clamp ratings, and bench startup before release. This is a topology proposal only.

## Coordinated phase-B shunt and barrel moves

The earlier count of 4,601 external barrel sites and the associated 10.282 mm Phase B length estimate are withdrawn. Every one of those sites fell below the south board edge at Y = −15.70 mm. The independent continuous driver-land measurement above is unaffected.

Both new candidates lie on the board and leave at least 0.25 mm from the edge to the 0.60 mm land. The opening clearance below uses the frozen front and back mask and paste union. Return length is the optimistic straight distance from shunt ground-pad center to the candidate barrel plus the distance from the barrel center to the nearest EP edge. It excludes detours through the driver pins and the sense-side reconnect.

| Shunt center and orientation | External via center | Lower bound | Land to original openings | Physical conflict |
| --- | --- | ---: | ---: | --- |
| (−11.00, −7.50), 0° | (−7.014873, −9.029873) | 4.357 mm | 0.159 mm | BZ1 |
| (−10.50, −12.25), 270° | (−9.239873, −13.629873) | 4.372 mm | 0.100 mm | C_BULK |

Reproduce with `python experiments/compact-routing-checkpoint/no-via-in-pad/check-group.py BOARD CAM_DIR` from the study root. Neither placement clears the fitted neighboring part. Even after relocating that part, the pad ring of the unchanged driver cannot pass one 0.60 mm top trace. Routing outside that ring requires multiple narrower conductors or a different driver footprint. Equivalence to the existing shunt/thermal return remains open. These results leave all five original vias in the control.
