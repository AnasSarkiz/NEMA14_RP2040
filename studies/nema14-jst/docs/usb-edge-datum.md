# NEMA14 JST USB edge-datum comparison

The HRO edge datum leaves all USB lands and retention-slot copper on the 35 × 35 mm board. It does **not** make the current interior placement usable: the separate candidate has 37 copper-spacing findings, including 34 overlaps, and eight fitted body-pair intersections. It is rejected, unrouted, and has not replaced the accepted source.

The supplied prior preview specifies USB X positions and directions, but its exact TSX and interior placement were not recoverable from the available files or project context. This comparison uses those USB coordinates with the **public draft 9193b3c compact all-top placement**, via `experiments/vreg-star/candidate.tsx` with copper disabled. It must not be described as a verified replay of that missing preview. The original accepted controller and both original boards remain unchanged.

## Edge datum and CAD

The [HRO TYPE-C-31-M-12 drawing](https://www.hestore.hu/prod_getfile.php?id=21618), revision A, 2020-12-08, puts the recommended PCB edge 5.79 mm from the locating-peg centre and the nominal mating face 6.28 mm from it: **0.49 mm drawing overhang**. The drawing gives ±0.05 mm for its PCB layout. The imported C165948 footprint, OBJ and STEP are retained without pad changes; SHA-256 references are in the existing catalog and new audit.

| Comparison | Power source X / Y / rotation | Data source X / Y / rotation | Drawing-predicted / native-CAD face overhang |
| --- | --- | --- | --- |
| Reconstructed CAD-mouth flush | 0.15 / 12.1499711 / 180° | −4.55 / −12.1499711 / 0° | 0.024404 / 0 mm |
| Literal 0.49 mm outward control | 0.15 / 12.6399711 / 180° | −4.55 / −12.6399711 / 0° | 0.514404 / 0.490000 mm |
| **Manufacturer peg-to-edge datum** | **0.15 / 12.6155672 / 180°** | **−4.55 / −12.6155672 / 0°** | **0.490000 / 0.465596 mm** |

The datum candidate moves 0.465596 mm outward from the CAD-flush control. Its PCB peg centres are Y=±11.71 mm, exactly 5.79 mm from the corresponding edge. The native CAD's physical peg-to-face distance is 6.25 mm versus the drawing's 6.28 mm. Physical CAD peg and PCB-hole centres differ by 0.005596 mm axially. Imported PCB-hole pitch is 5.799836 mm versus drawing/CAD peg pitch 5.78 mm (0.019836 mm total, 0.009918 mm per side); the nominal Ø0.60 mm holes surround Ø0.50 mm pegs. These differences are retained for fit review. The combined 0.024404 mm footprint-hole-to-CAD-face difference is recorded, not concealed by an arbitrary overhang allowance. Drawing/CAD revision and connector seating still require physical verification.

The study adapter calls the supplier component **with its actual rotation** before taking its CAD properties. Reusing an instance constructed at 0° for the 180° Power socket would leave its 0.42504355 mm centroid correction unrotated and misplace the CAD by 0.8500871 mm. Both final native transforms pass the real peg check. Native component centre is not the source-placement origin.

## Copper and drills stay on board

These measurements use actual polygons and capsule-shaped slots, not component boxes. Each USB retains 12 signal/power SMT lands, four plated retention slots and two NPTH locating holes. The two connectors preserve their functional signal nets; DP1/DP2 map to USB_DP and DM1/DM2 to USB_DM on Data. Power's data and SBU pins remain unconnected. The two combined GND and two combined VBUS lands replace the prior connector's duplicate physical lands without changing intended nets.

| Datum candidate, either USB | Minimum nominal edge gap |
| --- | --- |
| Retention-slot copper | **1.2103038 mm** |
| Retention-slot drill | **1.5103032 mm** |
| All USB copper | **1.2103038 mm** |
| All USB drills, including pegs | **1.5103032 mm** |

The existing board copper-edge rule remains **0.25 mm**. Native copper-to-edge checks and the independent full-placement edge screen both find zero violations. Native component/courtyard outline checks still report two errors: each full courtyard extends **0.7155882 mm** beyond the board. These are retained as native placement failures, separately from actual copper containment. `allowOffBoard` stays false: pinned checks 0.0.283 would use that flag to skip the child's copper-edge checks as well. A negative control moves USB copper 2 mm outward and requires native copper-edge rejection.

For a **screen only**, [JLCPCB's current capabilities](https://jlcpcb.com/capabilities/Capabilities) give regular routed-outline tolerance ±0.20 mm, hole position ±0.075 mm and plated-slot size +0.13/−0.08 mm. Subtracting 0.20 mm outline travel plus an explicitly assumed 0.05 mm copper growth leaves 0.960304 mm copper-edge distance. Subtracting 0.20+0.075+0.065 mm from the drill gap leaves 1.170303 mm. These budgets are not supplier acceptance. The unchanged slots also differ from HRO's recommendation: native width/hole is 1.20/0.80 mm versus drawing 0.90/0.60 mm; front length copper/hole is 1.80/1.20 versus 1.70/1.40 mm; rear is 2.00/1.50 versus 2.00/1.70 mm. Native nominal side annulus is 0.20 mm; position and positive hole-size tolerances alone can reduce it to 0.06 mm before copper variation. Native front/rear slot aspect ratios 1.50/1.875 are below the fab page's stated 2:1 guidance. **Connector land-pattern/slot/annulus and assembly qualification remain open; no footprint or manufacturing process is changed.**

## Actual placement failures

| Control | Native source errors | Unconsolidated native placement findings | Independent spacing findings / overlaps | Edge / drill-spacing / circular screw-copper findings |
| --- | --- | --- | --- | --- |
| Public compact placement with original USB | 0 | 0 | 0 / 0 | 0 / 0 / 0 |
| Reconstructed flush HRO | 27 | 101 | 37 / 29 | 0 / 0 / 0 |
| Literal +0.49 mm HRO | 20 | 102 | 37 / 34 | 0 / 0 / 0 |
| Manufacturer datum HRO | 20 | 102 | **37 / 34** | **0 / 0 / 0** |

The datum native total is 45 footprint-overlap, 37 pad-clearance, 18 courtyard and two component-outside-board findings. These count different predicates on related pairs and must not be added to the independent findings as new defects. Core consolidates them into 20 source error objects. Twelve components participate in independent copper conflicts:

| Component | Spacing pairs |
| --- | ---: |
| BZ1 | 6 |
| C_DRV_LOGIC, C_IO42, C_VM_SENSE, R_DM, R_DP, R_IA | 4 each |
| U_FLASH | 3 |
| C_IO49, R_BOOT, R_REF_H, R_VM_H | 1 each |

Every object, actual net and measured gap is in `audit.json` / `datum-independent.json`. The 34 overlaps are real projected copper intersections, not merely component boxes or a shell-overhang representation issue. Non-USB physical records, board, mount holes, four circular reserves, side JST, bottom encoder and top DNP poses remain unchanged in all controls. No accepted Kelvin/power copper was edited: this placement-only comparison deliberately generates **zero traces and zero vias**. Each control has **70 disconnected source nets** under the independent island check; this is not a newly routed connectivity result and does not replace the earlier 59-open copper comparison.

## Shells, insertion and access

SHA-verified supplier STEP solids confirm the datum Power connector intersects **R_PG, C_IO42, C_IO49, U_FLASH, R_USB_SENSE_L, C_VM_SENSE and R_REF_H**. Data intersects **BZ1**, volume 24.001018 mm³. This is eight fitted body pairs; no unreadable STEP fallback was needed. The control with literal +0.49 mm still has seven body-pair intersections. Outward placement alone has not recovered the required interior space.

Both USB solids clear all four full-height **3.2 mm-radius screw reserves**. Minimum distance is **5.180 mm for Power**, **0.780 mm for Data**. The existing JST seated, withdrawal and service-grip envelopes remain separate from the USB solids; the smallest gap across these screens is **14.206723 mm**. All unchanged fitted bodies retain their prior screw geometry.

A labelled engineering screen uses an overmold box 10 mm wide × 7 mm tall × 30 mm outward from the mating face, centred 1.6 mm above the PCB top. It clears the board's other fitted bodies and screw reserves; minimum screw gap is 6.088684/2.846457 mm for Power/Data. It is **not a selected USB cable model**, excludes intentional metal insertion into its own socket, and does not prove recessed-mouth, strain-relief, cable bending or hand access. No applicable enclosure or selected USB plug CAD was available. Enclosure aperture and wall thickness, actual plug mating/insertion and motor/magnet rear fit remain unverified.

## Reproduction and status

Pinned stack stays Core 0.0.2110, checks 0.0.283, CLI 0.1.2261, router 0.0.958, circuit-json 0.0.562 and Bun 1.4.2. No dependency bump or DRC suppression. From the study root, with local `node_modules/.bin` on PATH:

```sh
bun experiments/usb-edge/render.ts
python3 experiments/usb-edge/audit.py
bun experiments/usb-edge/test.ts
python3 experiments/usb-edge/test.py
XDG_CONFIG_HOME=.config tsci build experiments/usb-edge/candidate.tsx --routing-disabled --disable-parts-engine
```

The native CLI's expected result is **exit 1**, 20 placement error objects, with the same actual PCB/CAD records as the API output. The separate study package selects a schematic-disabled platform config while preserving PCB DRC; production config is unchanged. All four fresh source/physical replays, independent audit, pin mapping, bad-edge negative control, CLI rejection regression and TypeScript checking pass. Every compressed source manifest and the exact JST/STEP/audit board hashes are checked together. The guard calls the pinned project `node_modules/.bin/tsci` directly and passes with no global `tsci` on PATH; the first hosted run exposed and led to correction of that test-launch assumption. An early unbounded replay was stopped; the final bounded replay completed. `solids.py` additionally requires CadQuery 2.8.0; it uses OBJ broad-phase exclusion followed by STEP intersections for potentially overlapping bodies. `figure.py` produces the original projection visual; native top/bottom SVGs are also retained.

**Next placement work:** recover the earlier preview's exact interior source if available, or explicitly rework the Power-side flash/USB/driver-support cluster and Data-side buzzer placement around these verified USB envelopes. Requalify locality and all previously authored copper if its anchors move. Do not promote this candidate or launch full routing while these collisions remain. The accepted locality gate, earlier VREG native-length gate, inherited star drill margins and unapproved EP process remain open independently. Main, original boards and NEMA14 WAGO are untouched. No merge, order, supplier contact or process adoption.

![NEMA14 JST](../artifacts/iteration-15/usb-edge-review.png)
