# NEMA14 JST motor winding and sense pickup

The [paired-return board](../paired-shunt-returns/) at `848d16f5ee147ba908ca319a03bb31c0359d1a52` remains the routing control. This isolated trial connects the phase-A positive winding. It fails the Kelvin pickup and ground-return width checks, so fabrication stays on hold.

![Trial winding, existing sense pickup and two ground restrictions](winding-review.svg)

| Fresh measurement | Control | Winding trial |
| --- | ---: | ---: |
| Physically connected terminal nets out of 70, native and Gerber | 54 | 55 |
| Native shorts / copper clearance violations | 0 / 0 | 0 / 0 |
| Gerber shorted groups / named-region clearance errors | 0 / 0 | 0 / 0 |
| Refilled KiCad unconnected items | 34 | 33 |
| KiCad rule violations apart from 116 footprint-library notices | 0 | 0 |
| Plotted through vias, all with 0.30 mm drills and at least 0.45 mm lands | 218 | 226 |
| Top / bottom paste apertures | 356 / 0 | 356 / 0 |

The trial retains identical schematic records, PCB and CAD component records, lands, holes, keepouts and stencil definitions. All 96 fitted components stay on top. The bottom encoder remains DNP and its seven bare test points stay on the board. The enclosure and motor assembly use the control geometry. Rear motor mounting and harness fit still need physical verification.

## Why the winding cannot be accepted

The 0.45 mm winding runs from `R_SHUNT_A.pin2` to `J_MOTOR.A_PLUS` over 17.548 mm of XY copper on top, inner2 and bottom, using five new through vias. Fresh plots cover the complete nominal sweep within the 0.0002 mm numerical inset. The bottom track clips 0.03338 mm² of an existing sense-via drill. Its centreline passes 0.23133 mm from the centre of the 0.45 mm pickup land at (3.71628, −12.77301) mm. **A pad-cut test confirms that the winding can reach the amplifier even after removing the shunt land.** This is a same-net bypass, so an ordinary shorts check passes. A bottom-layer detour between the same two fixed winding vias could not clear the pickup in the measured local window. [Winding coordinates and Gerber measurements](winding-measurements.json)

With 54 original ground barrels, all previous ground pairs survive the 0, 0.20, 0.30 and 0.45 mm screens. At 0.60 mm the count falls from 946 to 903. At 1.00 mm it falls from 235 to 178. These counts measure connections between barrel centres in the eroded inner1 plot. The ground remains electrically continuous. The winding vias at (4.780, −12.160) and (8.410, −5.450) mm each cut an existing wide passage. The latter shares a constriction with the relocated power LED feed. Sampling 22 and eight local landing positions respectively found no replacement that kept both track endpoints and the affected width. Local additions to ground copper with up to 4 mm radius also failed to restore those widths.

The next layout change needs room for the outgoing winding and its return vias on the shunt side while keeping the amplifier pickup dedicated up to the shunt land. The measured minimum two-centre separation for a 0.45 mm track beside a 0.45 mm barrel at 0.15 mm clearance is 0.600 mm. Reserving that distance and both ground passages before routing is essential. The tests establish a constraint on this via arrangement. A new component position still needs native and plot verification.

## What the autorouter found

Capacity Autorouter 0.0.1169 received four remaining motor joins with 417 fixed paths. The staged request sets the routing minimum and nominal width to 0.45 mm from the first step, retains original fixed widths, reserves inner1 for ground and uses three explicit full-width pad escapes. The request preserves the two verified shunt returns and the USB copper. With effort 2 and a 75-second budget, the static reachability check rejected `U_DRV.OUT2B → J_MOTOR.B_MINUS` in 2.89 seconds wall time at 467,260 KiB peak RSS. It emitted no routed copper. The 55-net trial was a subsequent geometric repair.

On the driver side, releasing the existing VBB2 supply via and its two attached PD_VBUS tracks made a local phase-B landing possible. The tested attempts to reconnect that full-width feed around the new landing failed. On the JST side, a detour of the inner2 analog-output trace alone opened a phase-B landing. A separate top status-LED trace detour opened the driver’s phase-A negative landing. Those two isolated escapes preserved every original ground-width check and produced zero shorts or clearance violations in native and Gerber readback. KiCad reported both unfinished barrels as dangling. No winding was closed by those two escapes alone.

## Replay and review

[Router replay](router-replay.zip) includes the exact input, locked package, runner, resource record and status. Extract to a separate directory and run `npm ci`, then `bun trace-checkpoint-dec8.ts input.srj.json router 75 2`. The input SHA-256 is `4d18270cb4ac4a920863857b6cbb7c42841838679bcb5479c19e16b1c7876b9a`.

[Trial evidence](trial-evidence.zip) contains exact native board bytes, four copper plots, plated and unplated drills, both masks and both paste plots, independent native/KiCad/CAM reports, before/after ground evidence and the local landing diagnostics. Trial board SHA-256 is `6d4ea731079e06abb9535fb58b7729d9391699d8263e6be9505f741c58c8ceb7`. The bundle is for engineering review. The [control artwork and assembly image](../paired-shunt-returns/) remain the current accepted geometry.
