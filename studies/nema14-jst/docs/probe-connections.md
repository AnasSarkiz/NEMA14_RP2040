# NEMA14 JST: fixed-placement probe ties and screw-export comparison

The unchanged-export control is a separate, complete 102-component comparison based on exact `96793eb4a93fd594bc048e217970b4ad2986b2c6`. Review `experiments/probes-complete/index.circuit.tsx`; from that package, use the pinned native `tsci build --routing-disabled --disable-parts-engine`. The default entry discovers one circuit. Manual native TSX copper is present; no aggregate autorouter is run. The accepted controller, main, original boards, NEMA14 WAGO and the previously delivered logo screenshot are unchanged.

The 35 × 35 mm outline, both USB poses and shell-only overhang, side-facing JST, four screw reserves, bottom encoder, top DNP capacitors, all component poses, seven bottom probe lands/labels, corrected square mark and every original mask/paste feature remain fixed. All 36 original trace geometries/topology fields and 20 original-via records are preserved, including metadata; redundant computed trace lengths use the existing independently checked four-ULP semantics across platforms. Four real shunt-pad removal tests still require the actual pads; no winding-current copper is shared before the Kelvin pickup. Both original 0.60 mm returns remain **4.891754 / 4.752642 mm**, including access and finished top-to-inner-layer barrel travel.

## Actual copper, not net declarations

| Probe | Actual endpoint reached | Probe tie | Complete PCB net? |
| --- | --- | --- | --- |
| TP_SWCLK | U_MCU.SWCLK | yes | no remaining copper islands on SWCLK |
| TP_SWDIO | U_MCU.SWDIO | yes | no remaining copper islands on SWDIO |
| TP_RUN | U_MCU.RUN | yes | R_RUN.pin2 remains a separate island |
| TP_3V3 | L_BUCK.pin2, output rail | yes | other supply islands remain |
| TP_GND | U_DRV.EP through the actual V_STAR_A | yes | other ground islands remain |
| TP_BOOT_GND | U_DRV.EP through the actual V_STAR_A | yes | other ground islands remain |
| TP_BOOT | R_BOOT.pin2 | **no** | blocked fixed-placement endpoint |

These are six physical edges, not evidence that debugging, boot selection, power or the whole board functions. In particular, the ground and supply networks remain incomplete.

| Measured complete-board comparison | Placed control | Reproduced three-tie control | Six-tie candidate |
| --- | ---: | ---: | ---: |
| Traces / vias | 36 / 20 | 41 / 22 | 50 / 28 |
| Actual copper shorts | 0 | 0 | 0 |
| Spacing findings | 1 | 1 | 1, same inherited pair |
| Disconnected PCB nets | 61 | 60 | 59 |
| Native port-open errors | 302 | 297 | 292 |
| Native style warnings | 0 | 3 | 0 |
| New-polyline four-ULP diagnostic failures | — | 2 | 0 |

The one spacing failure remains C_REF ground pad to B_DRV_PLUS via, **0.085000972 mm against 0.15 mm**. Native checks retain one VREG length error and two USB component-bounds errors; the default CLI consequently exits 1. A passing comparison regression is not routed DRC or fabrication acceptance.

## What changed in the bounded probe comparison

The first three ties were regenerated against the corrected badge before extending them. The new candidate uses 14 short native authored fragments and eight ordinary through-vias, all **0.30 mm drill / 0.55 mm pad**. A via introduced only in the earlier local probe experiment moves to free the second debug escape; no original via or component moves.

The MCU/C_IO22 horizontal centerline is derived from transformed pad edges at y = −9.88003325 mm. The vertical SWDIO channel between R_XOUT and C_DV23 is x = −4.35800000 mm. After +20% width stress and unchanged 0.15 mm spacing, the available centerline bands are about 0.026 mm wide; the previous 0.05 mm grid alone could miss them. Exact fanouts, reachable ordinary-via fields and layer-specific branches replace that false search obstruction.

Short bottom pickups and separate inner-layer branches avoid crossing the RUN and clock probes. The new ground branches meet the old return only at the actual star annulus. Independent checks subtract every actual drill from copper. Barrel-cut controls preserve every annulus face but remove only vertical continuity, and each required barrel cut breaks its corresponding probe tie. All intended from/to net identities, native layers and actual widths are checked. No endpoint substitution or logical net label is accepted as physical copper.

Octilinear smoothing removes the long staircase approximations. Native style warnings fall 3→0, and **all 50 traces pass the existing four-ULP derived-length check**, with no cache rewrite or rule change. The rejected three-tie control's numerical diagnostics remain recorded separately. Every original fixed trace/via record remains exact.

All eight new via annuli clear the real pinned supplier-body projections, bottom/DNP/probe reserves, silk, board edge and both screw interpretations. Fresh body geometry is SHA-checked against the existing catalogue. +20% trace-width stress adds no short or spacing finding. New vias have positive stated-model hole-to-SMT and annular margins; all via and component-PTH inner-layer checks pass. The two inherited star-via tolerance failures remain, with the original drills; no smaller-hole alternative is adopted.

## Mask, paste and actual CAM

All seven native test lands retain their exposed 1.1 mm copper/mask openings and zero paste. Bottom paste remains the unrelated eight USB retention-slot apertures; total native paste remains 312. Actual Gerber readback confirms **both mask layers, both silk layers, both paste layers, outline and NPTH graphics are unchanged**. Eight new 0.30 mm plated-drill-file flashes and their 0.55 mm copper pads match the native XY manifest; all old drill tools/positions/slots remain.

New vias explicitly declare both-side solder-mask tenting, matching the unchanged mask output. This is neither epoxy fill nor copper cap/planarization. Pinned Gerber exporter 0.0.112 omits pcb_via mask apertures regardless of tenting flags; that limitation is documented and does not establish an untented-via capability. Here the output matches the declared closed-mask intent. Tenting and all dimensional assumptions still require manufacturing review; no fabrication process is approved.

Gerbonara 1.6.3 independently reads actual copper, mask and drill plots. Explicit millimetre primitive conversion is used for routed drill slots. Existing LR0/180 and G90-header reader warnings are retained. Exact aperture-definition-resolved command comparisons establish unchanged mask/silk/paste independently of those interpretation limits; no general CAM DRC claim is made.

## BOOT: the remaining placement decision

`R_BOOT.pin2` lies in a continuous free-space pocket bounded by D_PWR, R_BOOT.pin1, the board-edge inset and the native square screw exclusion. With nominal 0.16 mm / stressed 0.192 mm wire and the unchanged 0.15 mm spacing and 0.25 mm copper-edge limits, the pocket bounds are x = −16.213728…−15.206613 mm, y = 16.446…17.154 mm. Its area is 0.641495 mm².

The necessary ordinary-via axis domain inside that connected pocket is **empty**, even before actual-body and stricter foreign-drill restrictions. This uses continuous geometry, not grid exhaustion: retain a 0.55 mm annulus with 0.15 mm foreign-copper clearance, a 0.30 mm drill with the existing 0.115 mm own-SMT budget, and the board-edge/screw limits. No via-in-pad, microvia, edge wrap or alternative process is assumed.

A diagnostic vertical route toward an ordinary via below the resistor clears the *actual circular* screw reserve by 0.514016 mm under width stress, but overlaps the unchanged native square exclusion by 0.091276 mm². It is not adopted. Using the circle alone would conceal a native gate failure.

The upper escape needs a centerline at y ≥ 17.265002 mm, while the unchanged edge/stressed-width limit permits y ≤ 17.154000 mm: **0.111002 mm shortfall**. A downward R_BOOT translation of at least that amount removes this particular necessary bound; it does not by itself prove a complete route. If a placement change is authorized later, investigate approximately **0.15 mm downward** for positive residual corridor margin, then requalify both resistor pins, courtyards, screw/drill margins and full copper. No placement change is made here. The alternative is a separately validated general representation of actual circular exclusions, not a board-specific checker waiver.

![NEMA14 JST](../artifacts/iteration-23/BOOT-pocket.svg)

## Separate seven-tie screw-export diagnostic

`experiments/probes-round-reserve/index.circuit.tsx` is a second native entry, **not a promotion of the accepted board or the unchanged-export six-tie control**. It tests the general representation alternative above without any component movement. Only the northwest native circular keepout is exported as 128 overlapping, axis-aligned rectangles. The original center (−13,13), 3.2 mm radius, all four layers and placement exclusion remain the physical reference. Every band is constructed outward from the exact circle equation; a continuous analytic coverage proof and shrink-negative-control reject any loss of the original circle. The other three original circle records remain exact.

The cover reserves 32.466426 mm² versus the true circle’s 32.169909 mm²: **0.296517 mm² extra exclusion**, with at most 0.049232 mm radial outward excess. It is smaller than the pinned checker’s 40.96 mm² bounding square, but does not reduce the intended circular screw reserve. No Core patch, checker error suppression, numeric clearance change or product-specific exception is used. The independent geometry reader is extended to actually check axis-aligned rectangles and continues to fail closed on unsupported shapes; the original circle implementation and thresholds are unchanged.

The original-four-circle native control and the conservative-cover control contain **identical 52 trace / 29 via records**. The original representation retains two BOOT keepout errors; the cover has zero. BOOT uses an ordinary 0.30/0.55 mm through-via at (−15.583816,15.8), with separate top resistor access and bottom probe branch. No other component, footprint, original trace/via, pad, label, mask, paste or badge changes. Actual plated-drill readback quantizes the new BOOT X coordinate by 0.000016 mm (four-decimal-mm Excellon); the same process-budget annular margin remains positive at 0.009984 mm after including that shift. All added copper under +20% width stress clears the four actual circles by at least 0.180000 mm, exceeding the unchanged 0.15 mm rule. Native rectangle bounds and independent physical circle checks both apply.

The cover diagnostic reaches **all seven actual probe endpoints** and drops whole-board disconnected nets to **58**, with **zero shorts and the same one inherited C_REF spacing failure**. Native port-open errors are 290; VREG, two USB body-bounds diagnostics and the two inherited star-via tolerance failures remain. Each necessary ordinary-via barrel is independently cut while retaining its annular faces; the corresponding connection breaks. BOOT_PAD, SWCLK and SWDIO have no remaining copper islands; RUN, supply, ground and the board overall remain incomplete.

This option requires **explicit review of the keepout export representation** before promotion. It is not reported as passing the original four-native-circle input. If that original input must remain byte-for-byte, retain the six-tie result and the quantified resistor-placement decision instead. Both full-board native entries and actual digital CAM are saved separately; the original board and the delivered logo screenshot are unchanged. New vias have the same ordinary drill/pad process and closed-mask intent; no new fabrication process is assumed or approved.

## VREG: separate engineering recommendation

Keep the existing gate and copper unchanged. The exact A4988SETTR-T datasheet requires a 0.22 µF ceramic VREG-to-ground capacitor and a low-impedance star-ground layout; it does not state a numeric 1 mm trace maximum. [NEMA14 JST](https://www.allegromicro.com/-/media/files/datasheets/a4988-datasheet.pdf#page=10)

Pinned Core 0.0.2110 imposes the automatic 1 mm limit. The existing orientation-independent bound with the retained footprints, disjoint top courtyards, direct ground-to-EP contract and 0.16 mm copper is **1.6898703 mm before obstacles/barrels**, already 0.6898703 mm over the gate. The existing full-loop centerline reference is 5.951742 mm; clipping or fragmenting a reported span does not shorten that physical loop.

**Recommendation:** review the VREG acceptance requirement and actual whole-loop/ground architecture against the fitted manufacturer's requirements before more aggregate routing. Decide whether the literal direct-to-EP 1 mm criterion must remain with those physical locks, or authorize a documented alternative physical architecture/qualified process and whole-loop criterion for separate engineering validation. Do not raise the limit, substitute endpoints, shrink the thermal land or adopt filled vias as a probe-routing shortcut.

The whole-board locality gates, inherited spacing, VREG, two original star tolerance failures, unfinished routing and mounted motor/fixture/assembly qualification remain blockers. No merge, order, supplier contact or fabrication-readiness claim.

Local validation: both separate comparison regressions and TypeScript pass. The exact starting96793eb hosted run46448776414/job141953236256 passed all regression/source/electrical/placement checks and failed only the retained25/59 accepted-board locality gate. New-head hosted results must be read separately; the new parallel comparison job does not bypass that gate.

Hosted replay diagnostic on bcf0bc5 (run46463145743/job142004518510): a duplicate literal comparison of the rejected-control full trace list found one ULP in inherited trace31’s redundant cache (1.0897577941722632 versus1.089757794172263 mm), with identical physical fields. The original36 already passed the established four-ULP derived-cache guard. The duplicate literal comparison is removed; exact physical fields and four-ULP archive/fresh control cache checks remain. The rejected long-polyline control’s independent12/18ULP failures stay recorded; the candidate50/52trace gate and all geometry/rules are unchanged.


## Focused original-circle checker reproduction

Run `bun experiments/boot-checker/repro.ts` at the study root. It reuses the exact top/bottom BOOT trace records and all four original circles from the archived full-board control, without bands or router changes. The pinned trace-overlap checker reports one error per BOOT trace (two together). The existing `@tscircuit/math-utils` 0.0.36 circle-distance primitive measures nominal copper-to-circle gaps **0.679306 mm top / 0.520000 mm bottom**, both above the unchanged 0.15 mm limit; the final segment-to-AABB fallback instead measures −0.08 mm at each crossing of the square corner.

A clear-corner control reproduces a native error despite 0.614868 mm physical circle clearance. A true-penetration control is rejected by both circle geometry and the native checker, while the same crossing on a non-shared layer produces no native error; bottom/shared-layer penetration is also rejected. The circle primitive clamps centerline-intersection distance at zero, so negative radius-adjusted values indicate overlap rather than penetration depth. No reported failure is suppressed.

Pinned source inspection confirms two independent owners: checks 0.0.283 falls through to generic segment-to-bounds distance for circular keepouts, and Core 0.0.2110 separately exports native circles as diameter-by-diameter rectangular SRJ obstacles. A future checker correction alone therefore would not establish full-router access. Keep the original circles/six-tie comparison as control and the 128-band result as a separate diagnostic, **not a promoted board-specific workaround**. No Core/router patch or upstream PR is made. Exact fixture, per-segment measurements, native error objects and package-source SHA256 hashes are in iteration-25.
