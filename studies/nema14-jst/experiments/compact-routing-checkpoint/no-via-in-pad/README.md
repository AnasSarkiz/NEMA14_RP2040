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

## Heat spreading with existing copper retained

The earlier 17-barrel bank removed all foreign track obstacles. The new `--retain-tracks` screen preserves foreign-net top traces for the sheet model and foreign-net traces on **all four layers** for every through-via. Holes, pad-ring, existing barrels, edge setback and front/back Gerber mask and paste remain fixed. Analysis is confined to the local domain within 5 mm of the EP. The land contact model assumes an isothermal 0.60 mm land and 0.30 mm bore, and permits an ideal connection to the inner plane. It does not certify detailed refill, antipads, dynamic inductance, copper temperature, or the final shunt topology.

| Traces reopened | Reachable external bank | Thermal resistance from EP to ideal plane, 0.04 mm grid |
| --- | ---: | ---: |
| None | 0 | No terminal in the screened bank |
| SLEEP | 1 | 282.62 K/W |
| SLEEP, DIR, LED_G, PD_CFG, VM_SENSE, VREF | 5 | 156.79 K/W; largest share 41.9% |
| Same six, 70 µm outer copper instead of 35 µm | 5 | 81.28 K/W; largest share 41.2% |

The 0.08 mm grid gives 164.45 and 85.22 K/W for the six-net cases. The direct two-barrel control gives 10.05 K/W at either resolution. Reopening six nets is a routing *cost*, not six successful reroutes. The two shortest 0.35 mm branches individually interfere with SLEEP and the other five nets, respectively. A thicker outer layer improves lateral spreading but still exceeds the local 50 K/W engineering screen and would require rechecking fine geometry, finished copper and USB impedance on a specified stack. No price or process acceptance is assumed. Example invocation: `python experiments/compact-routing-checkpoint/no-via-in-pad/branches.py BOARD CAM_DIR --retain-tracks --reopen-net SLEEP --reopen-net DIR --reopen-net LED_G --reopen-net PD_CFG --reopen-net VM_SENSE --reopen-net VREF --sheet-um 70`.

The frozen NEMA14 WAGO order-source has one 0.50/0.30 mm via in U_DRV pin 29, a 3.20 mm square pad centered at (12.799873, −6.499873) mm; the compact control has two. With the same assumed barrel wall, depth and copper conductivity, one direct barrel is about 20.1 K/W to the ideal plane. Both designs set nominal phase current to 0.351 A. NEMA14 WAGO's analysis explicitly leaves guaranteed trip current and thermal qualification open. Its tolerance sensitivity reaches 0.391 A before an illustrative extra 5% error. The A4988's trip-error limits are specified at 2 V VREF; here VREF is 0.673 V. At nominal setpoint, the sinusoidal two-phase conduction estimate uses the sum of squared winding currents and two conducting switches, giving ~0.079 W typical or ~0.106 W at 0.43 Ω per switch under the datasheet test point. Hot on-resistance, switching loss, dissipation split, contact to the motor, actual plane temperature and the duty cycle are unknown. An installed junction temperature cannot be certified from the local model or the published 32 °C/W JEDEC-board value. The highest-value physical inputs are simultaneous phase currents, plane and package temperatures during hold/stepping and ambient on the tested WAGO assembly; use the same duty and load for the candidate comparison. [WAGO order source](https://github.com/AnasSarkiz/NEMA14_RP2040_V2/blob/1bedc87e95d88da2487e9e01c44a7dc101105816/artifacts/v2/order-review/order-source.circuit.json) · [WAGO phase-current screen](https://github.com/AnasSarkiz/NEMA14_RP2040_V2/blob/1bedc87e95d88da2487e9e01c44a7dc101105816/artifacts/v2/routing/phase-current-screen.json) · [Allegro ratings and thermal guidance](https://www.allegromicro.com/-/media/files/datasheets/a4988-datasheet.pdf)

For an A4988 design, the next layout-sized change is to move the driver, phase-B shunt and local bypasses together so the spreader reaches a contiguous via field outside the pad ring. Retain star/Kelvin separation, rederive the mask clearances, then test the full power copper. If changing that layout does not produce a defensible thermal path, a different package such as the HTSSOP DRV8825 opens two ends of the lead row for surface heat spreading but requires a driver, current-setting and firmware review. Standard tented through-vias outside the openings remain the process under evaluation. No filled via is assumed or approved.

The rigid-cluster check tests moving U_DRV, R_SA, R_SB, C_VM, C_CP, C_VCP and C_VREG together at 0.25 mm translations and all four orthogonal rotations. A translation of at least 1 mm defines a distinct same-angle pose. There are **zero** alternate placements with the existing courtyards, with BZ1 and C_BULK simultaneously removed, or when any one additional nearby component of area <15 mm² is removed (16 neighbors tested individually). The gate protects case screw areas and board boundary and ignores copper, making it optimistic. Moving only the two bulky parts cannot rescue this rigid cluster on the sampled grid. The A4988 option needs a **non-rigid** re-placement of shunts and bypasses with rewritten return copper. Replay with `python experiments/compact-routing-checkpoint/no-via-in-pad/driver-cluster.py BOARD`.

## Individual re-placement with the dual-source power trial

The nine-part placement in `individual-poses.json` fits the original compact outline and two fixed screw-head keepouts. Each trial component keeps its original native lands, including the 47 µF capacitor and buzzer. The A4988 rotates from 180° to 270° about its original center. The two shunts and the four bypass capacitors can move independently. The closest original fixed courtyard is 0.005 mm away, a placement-screen result only. No footprint or case enlargement is required to place these nine objects alone. Other power-circuit components still overlap.

From the study root, reproduce the poses with `python experiments/compact-routing-checkpoint/no-via-in-pad/individual.py CONTROL poses.json --relocate-bulk`. Build and plot the combined placement with `NEMA14_TRIAL_DRIVER=individual bun experiments/compact-routing-checkpoint/input-inrush/check.ts TRIAL.json --plot NEW_CAM_DIR`. Run `branches.py CONTROL CONTROL_CAM --individual-board TRIAL.json --trial-cam NEW_CAM_DIR` with and without `--retain-tracks`. The screen retains control CAM openings as well as new ones, and adds 0.08 mm clearance envelopes around moved pads. Some superseded lands and traces remain as obstacles. The result bounds these sampled placements, not every layout on this outline.

The preliminary 55-point top return centerline in `individual-branch.json` is **rejected**. It requires reopening A_MINUS, LED_G and V3V3, and its 0.60 mm via land at (−8.2201, −10.6550) overlaps the fresh top mask opening by 0.1001 mm and the top paste opening by 0.0191 mm (radial intrusion). It was generated using only relocated driver-group lands, before adding all power-trial pads. Both shunts are too far from this barrel even before detouring: from their pin-2 centers, A is 8.506 mm and B is 7.165 mm. This fails the 5 mm return budget. No part of that branch was installed in the board.

After including new power-trial lands and actual front/back mask and paste, the search found zero external terminals with existing tracks retained. Reopening all foreign tracks still yielded no 0.35 mm routed leg on this discretization. The optimistic continuous ground sheet with 14 candidate barrels gives 118.99 K/W at 35 µm, 61.59 K/W at 70 µm and 42.32 K/W at 105 µm (0.04 mm sheet grid). Only the latter passes the local 50 K/W screen and it still assumes a ground sheet throughout the neighborhood. This fails to establish a fabricable routing change or a required copper weight. A global increase would also change USB impedance, etch clearances and the process. No minimum board expansion follows from a bottleneck inside the driver pin ring.

Allegro's own alternate ET land pattern on page 19 has a 3.15 mm EP, seven 0.30 × 1.15 mm lands at 0.50 mm pitch per side, on 4.80 mm opposing centers. Using the same 0.15 mm copper clearance, its maximum single escape is 0.40000 mm, versus 0.42075 mm with the native footprint. Both are below 0.60 mm. The revised footprint closes rather than opens the bottleneck. The tested package therefore needs either several qualified parallel escapes with the shunt and switch neighborhood repacked, or a package with a different lead arrangement. A change in case size alone cannot increase this internal opening. Run `check-driver.py CONTROL --allegro-pattern`. [Allegro drawing, p. 19](https://www.allegromicro.com/-/media/files/datasheets/a4988-datasheet.pdf#page=19)
