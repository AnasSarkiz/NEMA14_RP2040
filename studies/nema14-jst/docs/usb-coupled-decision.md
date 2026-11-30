# NEMA14 JST: coupled placement and VREG decision

This is a separate digital engineering comparison from 415f55c. Nothing is promoted into the accepted controller. The 35 × 35 mm boundary, four screw reserves, opposite sideways USB poses with 0.890000 mm shell-only overhang, selected side-facing JST, bottom encoder footprint, top DNP capacitors, original 0.30/0.55 mm vias, current-sensing mapping and physical rules remain unchanged. Main and the original boards remain untouched. No aggregate routing, fabrication-process adoption, supplier contact, order or merge was performed.

## Results by scope

| Independent result | Unchanged full comparison at 415f55c | Isolated co-placed coupon | Full population with coupon restored |
| --- | ---: | ---: | ---: |
| Source components | 102 | 43 | 102 |
| Native traces / vias | 36 / 20 | 49 / 24 | 49 / 24 |
| Copper shorts | 0 | 0 | 29 |
| Spacing findings, including shorts | 1 | 0 | 57 |
| Disconnected nets | 61 | 22 | 58 |
| Top courtyard conflicts | 0 | 0 | 9 |
| Copper-edge / drill-spacing / screw-copper findings | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Actual supplier solid intersections | 0 of 92 bodies | 0 of 42 bodies | 5 of 92 bodies |

The coupon deliberately omits 59 support components. Its 22 open nets are not a complete-board improvement from 61 opens. Reintroducing those components produces the rejected final column. No partial zero-short result is complete-board acceptance.

The coupon explicitly places C_REF at (3, 8.5) mm; Q_BUZZER (−5.4, 2.6), D_BUZZER (−12.4, −1.8), C_BUZZER (−16, −3.6), gate resistor (−2.6, 0.8), pulldown (−2.6, 2) and C_IO49 (−5.3, 0.2). All are at 0°; the other MCU poses are retained. C_IO22 and C_DV23 are unchanged. All 19 MCU locality targets pass. The original 36 complete native trace records and 20 via records remain byte-equivalent in the coupon; widths, nets, layers and the four real Kelvin pickups are retained. Neither 0.60 mm return is rerouted; their prior measured totals remain 4.891754 / 4.752642 mm including finished barrel travel.

Thirteen new authored paths restore buzzer power, gate and PWM connectivity at the original 0.45 / 0.16 mm widths. Four new ordinary through-vias are 0.30/0.55 mm. Singular pcbPath appends a via-axis endpoint under the pinned Core and fails the existing narrow drilled-annulus contact guard. The previously verified pcbPaths representation preserves the intended annulus endpoints. Native coordinates and widths are checked against the authored plan; every added connection is tested after all drill holes are subtracted. Removing either required barrel breaks the corresponding multilayer connection. No guard was suppressed or upstream code changed.

Measured flyback wire is **6.907149 mm**, versus 13.324631 mm before displacement. The switch/supply/return loop is **28.608340 mm**, versus 35.399209 mm using the same convention and including two 1.4217 mm finished top-to-inner2 barrel segments. These are copper path references, excluding internal package paths. The unchanged +20% width stress finds 0 shorts / 0 spacing in the coupon. The new PWM via initially collided with the retained bottom encoder; moving only that via from (−1, 1.5) to (−1, 0.5) mm clears it. The final native screen includes the bottom footprint.

The original process assumptions give the four new vias adjusted hole-to-SMT margins of **0.519651, 0.491636, 0.587454 and 0.619864 mm**. All four adjusted radial annular margins are **0.010000 mm**; inner-layer screens pass. The **two inherited star-via adjusted failures remain**, minimum −0.040064 mm. These assumed tolerances and stack dimensions are a screen, not supplier acceptance. No filled/capped or smaller-hole process is adopted.

Native coupon checks still report **149 unconnected-port errors, three trace-length errors and two USB component-bounds errors**. The length errors are VREG ground 4.960966 mm, buzzer supply 4.749109 mm and its capacitor-side return fragment 1.407131 mm, each against an automatic 1 mm maximum. They are not waived. The CLI exits **1**, retaining the USB bounds diagnostics. Actual shell, lands, slots, pegs and copper/drill edge geometry are checked separately; `allowOffBoard` remains false. Shell-only overhang is not used to exempt copper.

## Full-population rejection

The nine courtyard conflicts are C_IO49/U_BUCK, U_FLASH/R_BUZZER_PD, U_BUCK/Q_BUZZER, U_BUCK/R_BUZZER_GATE, U_BUCK/R_BUZZER_PD, C_BOOTSTRAP/R_BUZZER_GATE, C_BUCK_IN/D_BUZZER, D_DATA/D_BUZZER and D_STATUS/Q_BUZZER. This directly identifies the buck/flash/ESD/status-support region that must be co-placed with the local coupon; routing alone cannot solve it.

Pinned supplier STEP solids, transformed by native CAD origins, rotations and positions, intersect in five pairs: U_BUCK/Q_BUZZER **0.236998 mm³**, U_BUCK/R_BUZZER_PD **0.010251 mm³**, C_BUCK_IN/D_BUZZER **0.712877 mm³**, D_DATA/D_BUZZER **0.445649 mm³**, D_STATUS/Q_BUZZER **0.211494 mm³**. Native OBJ bounds independently have the same five candidate pairs. The unchanged full control and isolated coupon have no native OBJ bound intersections, so their viewer meshes cannot intersect. Seven bare testpoint placeholders in the full board have no supplier body and are explicitly excluded from the body test; their copper is included. No enclosure, plug, hardware, thermal or assembly fit is claimed.

Fresh full-population native checks report 280 port-open errors, 3 length errors, 15 trace errors, 5 pad/trace clearance errors and 4 pad/pad clearance errors. Placement reports 2 placement errors, 2 USB bounds errors, 6 footprint overlaps and 3 courtyard overlaps. Native counts differ from independent physical/net counts by scope and representation; neither is treated as acceptance.

The necessary locality bounds independently reproduced from native pads on 415f55c also remain: INA240 A OUT to GPIO26 is 29.170929 mm Manhattan versus an 18.365632 mm chain allowance including R_IA's span. For the studied orthogonal passive poses, at least **10.805297 mm** anchor-separation reduction is necessary; moving only R_IA/C_IADC_A cannot work. U_BUCK.SW to C_BUCK_OUT2 is 17.225102 mm against 11.800096 mm through L_BUCK; the regulator/output capacitor must be co-placed, including the unchanged 4 mm input-bypass gate. These are necessary bounds, not placement results or global impossibility proofs. Channel B is not ruled out.

## VREG: a concrete design decision

The exact [A4988 Rev. 8 datasheet](https://www.allegromicro.com/-/media/files/datasheets/a4988-datasheet.pdf), page 10, specifies a 0.22 µF ceramic VREG-to-ground capacitor; page 12 specifies close, low-impedance grounding and a star under the driver. It does not state a numeric 1 mm VREG trace maximum. The pinned Core 0.0.2110 assigns this automatic limit in Capacitor_getAutomaticMaxDecouplingTraceLength and propagates it through getMaxLengthFromConnectedComponents. The unchanged test still enforces it.

An orientation-independent geometric bound rules out satisfying that limit with the retained physical footprints, disjoint top-side courtyards, direct C_VREG-ground-to-EP contract and 0.16 mm copper. The exposed pad is at least 1.5998703 mm inside the driver's courtyard; the capacitor ground pad is at least 0.25 mm inside its courtyard. Circular dilation by those amounts stays within each courtyard. Consequently, disjoint courtyards require terminal copper separation of at least **1.8498703 mm for any rigid rotation**. Even granting an optimistic full trace width of endcap overlap, the wire lower bound is **1.6898703 mm**, exceeding 1 mm by **0.6898703 mm before obstacles or barrel travel**. This is a scoped geometric proof, not a finite search rejection.

Six native controls retain the original process:

| Ground route control | Native wire, mm | Shorts / spacing | 1 mm pass |
| --- | ---: | ---: | --- |
| Existing | 4.960966 | 0 / 0 | no |
| Optimistic direct | 1.700131 | 1 / 1 | no |
| Rejected 0.87 mm wide diagnostic | 0.990131 | 1 / 2 | yes, physically rejected |
| GND3 endpoint diagnostic | 4.604766 | 2 / 4 | no; wrong retained endpoint |
| GND18 endpoint diagnostic | 3.228440 | 3 / 4 | no; wrong retained endpoint |
| Existing wire clipped only inside terminal pads | 2.381483 | 0 / 0 | no |

The clipped control's complete copper union differs by only 6.28×10⁻¹⁶ mm²; its actual terminal-center ground path remains **4.960966 mm**. The positive VREG leg is **0.990775 mm**. The corresponding centerline whole-loop reference is therefore **5.951742 mm**, excluding package/plane current distribution. Shortening Core's reported span by hiding copper in pads does not shorten that whole physical loop, and still cannot pass 1 mm. None of these controls is adopted.

**Recommendation:** review the VREG acceptance requirement against the exact driver and the actual whole decoupling loop before another complete routing effort. The concrete question is: **must the direct 0.16 mm C_VREG-ground-to-exposed-pad wire remain ≤1 mm with these top-side footprints and disjoint courtyards, or may a documented, datasheet-backed whole-loop/impedance criterion be engineered and approved?** Keeping every listed condition makes the present requirement geometrically infeasible. This is not permission to choose a larger limit, substitute an endpoint, change a footprint, move assembly below, or approve filled exposed-pad vias. Any different physical architecture/process needs its own review and qualification.

## Analysis correction and reproducibility

An OR-Tools 9.12.4544 affine absolute-value control produces 11193 for x=−5720 in abs(x+5473), where the correct result is 247. Binding the signed affine expression to an intermediate variable before add_abs_equality fixes the control and five signed cases. Native PCB results and frozen source are unaffected. Earlier optimizer rejections involving that affine form are **inconclusive**, not board impossibility evidence. The analysis helpers are corrected without changing OR-Tools, Core or physical rules. The corrected finite full-domain search remains infeasible only in its retained 0.1 mm / 2400-choices-per-part domains; it is not a global proof. The fine local coupon succeeds and is verified natively.

Run with the frozen study dependencies and requirements-geometry.txt:

```sh
python experiments/usb-zones/test.py
python experiments/usb-coupled/test.py
```

The second regression performs fresh API and native CLI generation for both coupon and rejected full-population comparison, exact physical-field comparison, drilled-copper continuity with missing-barrel controls, unchanged-copper checks, process/width stress, six native VREG controls and the independent bound. The existing full-board four-ULP cache regression is unchanged. The new, longer authored coupon paths use a segment-operation forward-error bound only for redundant trace_length caches; every coordinate, width, layer, net and endpoint field remains exact, and all native length thresholds remain enforced. Local body checks use optional CadQuery 2.6.1 / cadquery-ocp 7.8.1.1.post1 plus the already pinned native OBJ files; they are not image substitutes.

No fresh viewer images or Library IDs are supplied: the complete comparison fails clearance and actual body-intersection gates. The earlier rejected images are preserved and not resent. Complete routing, manufacturing acceptance and physical insertion/fit remain unverified.

## Hosted comparison correction

The e68613b hosted run 46423554403/job 141864609803 passed all earlier regressions, then stopped at the full-comparison frozen-record equality assertion. The new regression now emits the first archived/fresh control field difference, applies the existing four-ULP archive check with exact physical fields, and generates a same-runner control before asserting complete native trace/via record equality. This preserves the byte-level candidate/control check without treating cross-machine redundant floating-point caches as authored copper. No physical source, native threshold, archive tolerance, footprint or process is changed. Exact follow-up CI is recorded on the draft.
