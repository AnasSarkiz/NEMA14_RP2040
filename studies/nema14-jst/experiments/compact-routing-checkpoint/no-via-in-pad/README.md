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

## Parallel off-pad copper comparison

Run `python experiments/compact-routing-checkpoint/no-via-in-pad/branches.py BOARD CAM_DIR`. Reopening foreign tracks but retaining fixed pads and holes permits two independent 0.35 mm trial escapes, with off-pad barrels at (−8.6049, −11.7400) and (−4.0199, −15.0650) mm. Both lands clear the original mask/paste openings by 0.090 mm. Top trace-to-foreign-land clearances are 0.180 and 0.160 mm. The paths run 2.349 and 2.839 mm outside the exposed pad, leaving limited distance for a complete ≤5 mm shunt return. The 0.075 mm opening sensitivity leaves only 0.015 mm nominal margin. The other three signal vias are unchanged.

At assumed 35 µm outer copper, 25 µm barrel plating and 0.20 mm to the reference plane, the two narrow legs divide steady current 54.5%/45.5%. At the nominal winding setpoint 3.3 × 10/49 ÷ (8 × 0.24) = 0.351 A, a deliberately conservative 0.702 A combined excitation gives 0.382 A and 0.320 A and a 1.32 mV modeled DC drop. This excludes pad/plane spreading, switching return inductance, tolerance in the current setting and transient overlap. The independent Kelvin connections still require a specified star point and a real routed/shunt measurement. DC sharing alone does not establish current capacity at operating temperature.

A second 2-D square-grid sheet model allows all available top copper to spread heat out of the pad. At 0.04 mm resolution the EP-to-plane **copper-only** path measures 10.05 K/W for the two control barrels, 160.95 K/W with two external barrels, and 50.05 K/W for a speculative 17-barrel bank. Corresponding 0.08 mm results were 10.05, 168.40 and 51.69 K/W. One barrel in the larger bank takes 44.9% of the modeled heat/current on the fine grid. The model treats EP and inner plane as isothermal terminals, omits board/die/ambient heat transfer and reopens all foreign tracks. These are local path resistances, not package junction-to-ambient ratings or a prediction of junction temperature. Manufacturing, the 1 mm ground paths, original top power copper, both senses, the three signal escapes and thermal performance would have to coexist in an actual routed design.

Allegro recommends a low-impedance star near the device and describes the direct under-pad connection as ideal. The modeled off-pad path cannot claim the original thermal evidence. Retaining the tested A4988 requires a qualified alternative heat-spreading path or a measured thermal budget with actual motor, closed installed configuration and the released duty cycle. [Allegro layout guidance, page 12](https://www.allegromicro.com/-/media/files/datasheets/a4988-datasheet.pdf)

The TI DRV8825 is a review alternative only. STEP/DIR and 1/16 operation are available with a 15 V supply. Its 28-pin HTSSOP footprint, power and charge-pump pinout, mode strapping, timing, and VREF/current relationship differ. The same 0.24 Ω shunts would need approximately 0.421 V for 0.351 A using its factor of five, versus 0.673 V for the A4988. Its exposed pad still needs a validated off-pad thermal design. It is absent from the candidate BOM. [TI DRV8825 datasheet](https://www.ti.com/lit/ds/symlink/drv8825.pdf)

**Control replay.** GitHub's Ubuntu runner reproduced the expected native digest exactly at f11e7e7. On the Mac, 29 of 41,576 vertices in the sole changed plane boundary differed by at most 1.78 × 10⁻¹⁵ mm. The symmetric-difference area was 1.59 × 10⁻¹⁶ mm². All other 5,319 elements matched. This local floating-point discrepancy is distinct from the hosted release failure. The strict digest check stays in force. [Hosted signal-via-escapes job](https://github.com/AnasSarkiz/NEMA14_RP2040/actions/runs/48881092445/job/150322540193)
