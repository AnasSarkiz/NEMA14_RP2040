# NEMA14 JST: routed USB control and native viewer capture

**The requested clean board is not achieved.** The sideways USB layout has been tested against actual retained copper. It has **48 independent shorts, 62 spacing findings and 59 disconnected nets**. It remains a rejected experimental control. The accepted controller, main and original boards are unchanged. No further controller autorouting, merge, order or supplier contact occurred.

## Actual copper, not an unrouted zero-short result

`experiments/usb-clean/candidate.tsx` integrates the HRO sideways Power/Data placement from the prior draft with the existing native copper-bearing VREG-loop comparison. Power/Data retain their opposite edges and manufacturer peg-to-edge datum. The 35 × 35 mm outline, side JST, bottom encoder, original 0.30 mm via drills, current-sense pin contract and all non-USB poses remain unchanged.

| Independent Circuit JSON check | Prior copper comparison | Sideways USB API | Sideways USB native CLI |
| --- | ---: | ---: | ---: |
| Actual traces / vias | 45 / 22 | 45 / 22 | 45 / 22 |
| Copper shorts | 0 | **48** | **48** |
| Spacing findings, including shorts | 0 | **62** | **62** |
| Drill-spacing findings | 0 | **1** | **1** |
| Copper board-edge / screw-reserve findings | 0 / 0 | **0 / 0** | **0 / 0** |
| Disconnected nets | **59** | **59** | **59** |

All 45 trace paths preserve their coordinates, widths, layers, actual endpoint owner/pin identity and net identity. Numeric port IDs change when replacing USB footprints; the preservation check compares semantic ownership rather than mistaking renumbering for mutated copper. All non-USB physical component records are exact. No router was run to produce these paths; they are the existing partial copper. Open-net count is not native port-error count.

Pinned native checks also retain 37 pad/pad, two pad/trace, 15 trace-overlap and two via/pad findings as separate predicates. Do not sum those predicates as distinct shorts. The full native routing check reports 285 unconnected-port diagnostics, one trace-length error and four style warnings, plus collision diagnostics. Source-trace width matching reports zero findings, and continuity checks report zero non-contiguous traces; these do not establish complete connectivity or acceptable routing.

The new drill pair is the Data USB retention slot `pcb_plated_hole_5`, centred at (−0.224888, −11.209874) mm, and V3V3 `pcb_via_20`, centred at (0.58, −12.0) mm. True drill-edge gap is **0.367369618 mm** against unchanged **0.45 mm**: deficit **0.082630382 mm**. This is additional to the previously documented original-hole star tolerance failures. Changing a hole or threshold to clear it was not attempted.

The VREG ground trace remains **4.960966110 mm**, with native source maximum **1 mm**. That diagnostic is retained. Earlier source/assembly evidence and the two star-via process failures still apply; no filled-via or smaller-drill process is assumed.

## Bounded placement work and measured obstruction

Three finite placement comparisons were attempted on a 0.2 mm grid, with 500 or 1,200 retained poses per part and a 90-second solver budget. The original driver/shunt cluster control, a separate physical-packing comparison retaining fixed-endpoint constraints, and a distinct rigid driver-cluster translation (−5.3, −3.0) mm produced no feasible candidate in their enumerated domains. This is **not proof that all 35 mm placements are impossible**. Failed trials were not applied to the rendered control or promoted. The locality gate remains unchanged; the physical comparison is explicitly not electrical acceptance.

The translated cluster clears the fixed INA240/JST courtyard conflict only after more than 5.2255 mm leftward movement at that vertical position; the tested −5.3 mm translation gives approximately 0.0745 mm nominal separation. It preserves internal driver/shunt geometry for the placement experiment, but connector-bound copper would need reconstruction and requalification before any integration. No translated copper is presented as valid routing.

A stronger local bound explains why moving only USB resistors cannot fix the current layout. The MCU north courtyard ends at **Y=9.1000685 mm**; Power USB's rear courtyard starts at **Y=9.5414364 mm**. The remaining strip is **0.4413679 mm**, while the resistor's smallest orthogonal courtyard height is **1.040004 mm**. It lacks at least **0.5986361 mm**, even before adding separation margin.

Enumeration of all four resistor rotations and all non-overlap sides of those two fixed courtyards gives optimistic pad-to-pad Manhattan lower bounds **3.2198955 mm for R_DM** and **3.6199455 mm for R_DP**, both exceeding the retained **3 mm** targets. This bound ignores every other component, copper and screw, so it cannot be blamed on a router. Keeping these MCU/USB poses cannot satisfy the target merely by moving the resistors. Recovering the north strip needs at least approximately 0.60 mm of additional space, plus the associated crystal/buzzer/decoupling co-layout. Moving a connector further out is not an accepted alternative to the manufacturer datum. Rotation or larger internal rearrangement remains possible and unproven.

## HRO drawing and Adom comparison; no footprint change

The [Adom TYPE-C-31-M-12 page, version 1.0.1](https://wiki.adom.inc/p/pg_vwktxrffns) documents a correction to the [HRO drawing dated 2020-12-08](https://www.hestore.hu/prod_getfile.php?id=21618), distinct from its older footprint revision. It lists a 0.60 mm plated-slot width, 0.90 mm slot copper width and different slot lengths from this draft's imported 0.80/1.20 mm pattern. Its signal-pad length is 1.14 mm; this import uses approximately 1.30 mm. The positioning-hole pitch also differs slightly. This is a concrete source-supported comparison for a future separate footprint candidate, **not permission to shrink imported slots arbitrarily**. No Adom code was copied, no footprint was changed, and no supplier acceptance or assembly fit was inferred. Original HRO pin mapping and the shell-only overhang remain exact in the tested control.

## Genuine tscircuit 3D views

The top and bottom PNGs are unedited browser screenshots of the **actual native tscircuit dev viewer**, 3D tab active, showing viewer version **0.0.652**. They are not a CAD renderer, plotting projection or generated illustration. The frozen viewer input preserves every native record except the OBJ URL transport: it embeds the existing supplier OBJ bytes, checked against the catalog SHA-256 values. CAD transforms, PCB, copper and error objects remain unchanged. `viewer-source.json` binds that input to the tested source.

The restored environment initially lacked a usable browser. A Chromium headless runtime was extracted from standard Debian packages in a private temporary directory. The native viewer's exact Manifold 3.5.1 JS/WASM dependency was supplied locally when its CDN request failed. Renderer code and versions were not changed. The PCB tab's WebGPU failure is distinct from the successfully loaded 3D viewer and is not a PCB-check result.

The bottom image shows the **bottom encoder footprint**. The source still marks U_ENCODER as DNP, so the native viewer omits its fitted body. It was not silently populated for the picture. Top-side DNP capacitor status remains unchanged. Actual enclosure/cable insertion and physical assembly fit are still unverified. The screenshots illustrate this rejected control and must not be described as a clean or fabrication-ready board.

## Reproduce

Use the existing frozen study toolchain. From `studies/nema14-jst`, with the pinned Bun available:

```sh
bun experiments/usb-clean/render.ts
./node_modules/.bin/tsci build experiments/usb-clean/candidate.tsx --routing-disabled --disable-parts-engine
python3 experiments/usb-clean/preserve.py
python3 experiments/usb-clean/compare-copper.py
python3 experiments/usb-clean/corridor.py
python3 experiments/usb-clean/test.py
```

The native CLI intentionally exits **1**, retaining placement failures. The independent checks expose real copper failures rather than claiming success from disabled routing. The separate viewer setup/capture scripts document local runtime requirements; their supplier assets are unchanged. No routing or manufacturing gate was waived. Main and NEMA14 WAGO remain untouched.
