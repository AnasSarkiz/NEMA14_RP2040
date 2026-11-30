# NEMA14 JST staged placement comparison

This is a separate rejected experiment, not a change to the accepted controller. Main, both original boards and NEMA14 WAGO remain untouched. There was no full-router rerun, footprint change, process adoption, merge, order or supplier contact.

## Proven progress

The native-landmark MCU group contains the MCU, crystal, series/load parts, USB resistors and twelve decouplers. A bounded local model with 0.001 mm translation resolution closed **19/19 internal locality targets** with non-overlapping courtyards. Board-aware co-placement then put this group in the lower-left and the buzzer in the upper-left, with the driver/shunt/Kelvin geometry fixed. A staged residual placement supplied explicit TSX positions for all 101 top courtyards. Five small local corrections, followed by an 0.08 mm bulk-capacitor shift, removed the remaining true shorts and test-pad edge incursion.

The separate USB comparison uses opposite edges with Power X = −4.55 mm and Data X = +4.55 mm, retaining the side-facing orientations. Native CAD plus the exact pinned supplier OBJ give **0.890000 mm shell overhang**. Each connector retains all 12 SMT lands, four plated retention slots and two NPTH pegs on board. The 35 × 35 mm outline, four 3.2 mm screw reserves, side JST, bottom DNP encoder footprint, top DNP capacitors and current-sense pin mapping remain intact. Along-edge USB locations changed only in the separate experiment.

## Actual copper results

| Check | Published rejected control | Same retained-copper control | New experiment |
| --- | ---: | ---: | ---: |
| Authored traces / vias | 45 / 22 | 36 / 20 | 36 / 20 |
| True copper shorts | 48 | 34 | 0 |
| Spacing findings, including shorts | 62 | 37 | 1 |
| Drill-spacing findings | 1 | 0 | 0 |
| Copper-edge / screw-copper findings | 0 / 0 | 61 | 0 / 0 |
| Disconnected nets | 59 | See fair-comparison.json | 61 |
| Top courtyard overlaps | 18 independent courtyard pairs | — | 0 independent courtyard pairs |

The fair control removes exactly the same nine displaced buzzer paths and their two vias from the archived data. It avoids attributing those removals to a routing improvement. **All 36 retained paths preserve actual coordinates, widths, layers, net identity and physical driver/shunt anchors; all 20 retained via geometries preserve the original 0.30 mm holes and 0.55 mm pads.** Nothing here is a completed routed board.

Four independent actual shunt-pad cut checks pass, with no shared planar winding copper outside the pad. Both 0.60 mm sense-ground returns retain their prior drill-subtracted continuity geometry and measure **4.891754 / 4.752642 mm including access to the via axes and finished-stack barrel travel**, below the unchanged 5 mm target. This does not qualify stack tolerances or thermal performance.

The native API and the user's pinned entry point were both tested:

```sh
tsci build experiments/usb-zones/candidate.tsx --routing-disabled --disable-parts-engine
```

The CLI correctly exits **1**, retaining two USB component-bounds-outside-board diagnostics. `allowOffBoard` remains false; no child copper/drill edge checks are skipped. Independent geometry shows only the shell overhang, with minimum USB copper/drill edge distances approximately **0.785900 / 1.085899 mm**. The native full routing checker separately retains **302 unconnected-port errors, one VREG length error and one pad/via clearance error**. Port-error count is not open-net count. Selected individual checks returning zero do not overrule that full checker or the independent spacing failure.

## Why this candidate remains rejected

1. **C_REF ground → retained B_DRV_PLUS via** has only **0.085000972 mm** copper spacing, versus unchanged **0.15 mm**. With the same X/orientation, the capacitor center must move from Y = −1.45 to at most **−1.675767 mm**. The bulk capacitor then needs another **0.216809 mm** downward move, but only **0.056847 mm** remains before the Data USB courtyard. This particular local fix is short by **0.159962 mm before added margin**. It is not a global infeasibility proof and does not authorize extra overhang.
2. Actual native-pad locality improves from **42/59 in the rejected USB control to 47/59**, but **seven previously passing targets regress**. All 19 MCU-local targets pass. The unchanged accepted controller is a different source and retains its separately reported **25/59** gate; these counters must not be conflated. Exact failed rows are in validation.json and native-pad-locality.json. The hard-retention residual model was infeasible; a separate physical-only study is not accepted in its place.
3. The moved buzzer's supporting diode, MOSFET and capacitor still require co-placement. Its actual new flyback and switching copper is absent, not reused at stale coordinates. Optimistic new pad-edge lower bounds already total about **10.04 mm for the two flyback legs and 74.78 mm for the three switch/supply legs**. These are unrouted lower bounds, not routed-loop results. Restoring the old paths would be invalid.
4. Existing manufacturing gates remain: **two assumption-adjusted via-to-SMT failures**, minimum margin **−0.040064 mm**, and one negative position-only margin. The same unchanged +20% width screen has **0 shorts / 1 spacing finding**. Original drills remain. No alternate drill or filled/capped/planarized process is approved. The screen's named profile and unconfirmed assumptions are retained in process-screen.json.
5. The VREG ground path still has the unchanged native 1 mm maximum and actual 4.960966110 mm wire length. Enclosure, actual cable insertion/removal, rear fit, assembly and manufacturing/CAM acceptance remain unverified. No improved qualified geometry exists for a fresh 3D delivery; no rejected old images were resent.

The next useful placement stage must include the buzzer's entire diode/MOSFET/capacitor loop and reserve the existing power/Kelvin copper as obstacles while jointly placing C_REF and the bulk capacitor. It must also retain the seven electrical targets. This evidence does not establish that a locked mechanical requirement must change.

## Hosted regression diagnosis

At exact commit c8b3b850653fcb27cb0a88e4d1f21e18da2eef8e, hosted run 46404841262 / job 141800381377 exposed the first field difference as `pcb_trace/31/trace_length`, on AUTHORED_SENSE_B__2: archived **1.0897577941722632**, fresh **1.089757794172263**. The difference is one floating-point ULP, **2.220446049250313e−16 mm**, in a redundant computed cache. It was not an endpoint annotation difference.

The regression now independently recomputes every wire-only length using the pinned Core length semantics, permits only four ULPs in that derived cache, and compares every route coordinate, width, layer and other record field exactly. A coordinate change of even one representable value is rejected. Native engineering thresholds and diagnostics are unchanged. Local fresh API/CLI replay and TypeScript checks pass; final exact-head hosted status must be read separately.


## Reproduction

The numerical planners are diagnostic only and additionally require requirements-placement.txt. The native regression uses the ordinary frozen lockfile and requirements-geometry.txt; it does not run a nondeterministic optimizer in CI.

```sh
ZONE_USB_SWAP=1 python experiments/usb-zones/micro-continuous.py --board --overhang .89
ZONE_USB_SWAP=1 python experiments/usb-zones/complete-placement.py --physical-only
python experiments/usb-zones/correct-targeted.py
bun experiments/usb-zones/render.ts
python experiments/usb-zones/audit.py
python experiments/usb-zones/critical.py
python experiments/usb-zones/process-screen.py
python experiments/usb-zones/test.py
```

Optimizers may find different arrangements; the committed physical-poses.json and corrected-poses.json freeze this exact tested trial. Re-run the full geometry/electrical screens after any regeneration. The corrected-poses source and candidate.circuit.json.gz are the definitive delivered comparison; the archived physical and spacing controls preserve the preceding rejected trials.

## Subsequent analysis correction

See `usb-coupled-decision.md` and iteration-18. The OR-Tools affine absolute-value control makes earlier affected optimizer rejections inconclusive. The corrected helper uses an explicit signed intermediate; the frozen native PCB counts, poses and rejected controls above remain unchanged. No global infeasibility follows from the earlier finite searches.
