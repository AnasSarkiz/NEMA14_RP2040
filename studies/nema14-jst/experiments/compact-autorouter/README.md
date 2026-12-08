# NEMA14 JST autorouter comparison

## Phase A shunt pickups

The two phase A current-sense inputs now have independent copper from the actual shunt pads. The positive pickup runs 1.996 mm on top. The negative pickup runs 4.507 mm across top copper and an inner1 section with two 0.45 mm pad / 0.30 mm drill vias. The status LED remains connected after moving one via. Its ring is 0.163 mm from the nearest plotted mask opening. Both winding-current terminals remain disconnected. The three-terminal Kelvin topology, final stackup and physical performance still require verification. [Measurements](phase-a-pickups.json) · [Replay inputs and independent readback](phase-a-pickups.zip)


## Regulator input and power indicator

The retained routing closes the diode-to-regulator power net at 0.45 mm on the outer copper. The original power-indicator endpoints remain joined. The lower-risk MCU via position improves mask clearance. Refilled KiCad measures 49 unconnected items and the native and plotted checks agree on 51 complete nets. [Measured check results](logic-feed.json) · [Route candidates, input files and independent plot readback](logic-feed.zip)


## RP2040 supply feed

The 5.5 mm local search reached two legal through-via positions on the isolated seven-terminal MCU rail. Twelve single-via routing alternatives were found across that group and the previously isolated flash bypass capacitor. The retained 0.25 mm inner2 routes join both groups to the regulator output and preserve existing copper. Refilled KiCad now has 50 unconnected items. The flash IC still needs a supply connection. [Branch measurements](mcu-supply.json) · [Source geometry, plotted copper, drills and router replays](mcu-supply.zip)


The surface-mask-only Freerouting replay finished one pass in 144.08 s at 528,616 KiB peak RSS. All 57 new via rings cleared the plotted solder openings. Fifteen via positions crossed protected return corridors, and refilled KiCad found 62 opens on 33 nets. The retained board uses the two independently checked bypass landings documented in [masked-landings.json](masked-landings.json).

## Fully masked capacitor vias

Two added through vias connect the phase A amplifier bypass and top DNP encoder bulk capacitor to the regulator. Native copper and Gerber readback agree on 20 separate 3.3 V groups. Refilled KiCad reports 52 unconnected items and 116 footprint-library findings. No existing connection split. The via measurements and checks are specific to this development board. [Per-via and branch measurements](masked-landings.json) · [Engineering plots and replay evidence](masked-landings.zip)

## Coordinated rerouting and three retained power connections

Freerouting 2.6.0 attempted routes on 35 named nets on the 31.4 mm board with 522 KiCad copper objects fixed, after removing 411 objects on 30 signal nets. KiCad read back 55 unconnected items across 28 nets with the original LED orientation, and 64 across 35 nets after rotating the LED 180° at the same center. Both trials recovered every fixed object. The original orientation left one 0.000036 mm dangling segment. Both retained the existing 116 footprint-library findings. KiCad net completion fell from 50/70 to 42/70 and 35/70 respectively. The active design retains the original placement and every previous trace and via. It incorporates three separately reconstructed, width-graded top branches and has 54 unconnected items with 50/70 complete. The compact native, CAM, assembly and refill checks are recorded for the active board. The full reroutes are comparison-only KiCad runs.

[Results and per-net counts](coordinated-results.json) · [Solver inputs, outputs, DRC and engineering plots](coordinated-evidence.zip)

The control is the 31.4 mm, four-layer, single-sided board at [6160ec1](https://github.com/AnasSarkiz/NEMA14_RP2040/commit/6160ec110675773a33482b4ab31803504e8983e3). It has 325 trace records, 170 through vias, 96 fitted parts on top and seven bare test points plus the DNP encoder on the bottom. All candidates retain the control's component placements. The active assembly and copper are selected independently of this experiment directory.

## Measured results

Each row uses a fresh Circuit JSON polygon check, independent Gerber readback and a refilled KiCad 10.0.8 DRC. The flash and USB candidates preserve the control's original via barrels and cut clearance in the inner ground plane around new barrels and changed inner1 copper. The clean stages start from component placement with no board copper or ground pour. The 116 KiCad footprint-library warnings present in the control are omitted from the last column.

| Candidate | Whole nets connected out of 70 | KiCad unconnected | Native shorts / spacing | Gerber shorted groups / spacing | Other KiCad findings |
| --- | ---: | ---: | ---: | ---: | --- |
| Control | 50 | 60 | 0 / 0 | 0 / 0 | 0 |
| Existing copper, logic supply | 50 | 60 | 0 / 0 | 0 / 0 | 8 track-width findings |
| Existing copper, flash data | 50 | 60 | 4 / 36 | 1 / 2 | 3 shorts, 11 spacing, 3 hole clearance, 2 mask bridges |
| Existing copper, USB pair | 51 | 58 | 0 / 6 | 0 / 5 | 6 spacing, 3 hole clearance, 1 drill-to-drill |
| Clean placement, four winding nets | 4 | 260 | 0 / 0 | 0 / 0 | 0 |
| Clean placement, thirteen power and motor nets | 13 | 236 | 0 / 2 | 0 / 2 | 11 edge, 2 hole clearance, 1 drill-to-drill, 1 copper clearance |

The default pipeline in **@tscircuit/capacity-autorouter 0.0.958** is the preloaded-trace graph pipeline. The study used Core 0.0.2110 and tscircuit 0.0.2764 from the board project. The native four-layer request had 552 obstacles, 325 trace records and 90 requested connections. It failed its reachability check in 7.426 s on R_VM_L.pin1 to U_MCU.GPIO28. Those VM_SENSE terminals already share copper. The residual input replaces the 90 requests with 60 connections between measured physical islands on 20 open nets, retaining pad layers, net ownership, route widths, the 0.45/0.30 mm via values and through-only drilling.

The full residual preloaded run exited 137 during port-point pathing. A second representation used 734 layer-specific fixed trace obstacles and 133 extra inner1 reference reservations. That whole-board run was killed after 12.442 s at 2,553,204 KiB maximum RSS. The native clean 70-net request stopped after 2.718 s on two 3.3 V branches at C_IO42, U_MCU.IOVDD42 and C_ADC.

The flash candidate reached both QSPI_SD0 terminals but lost the phase B ADC connection and introduced shorts. The USB candidate joined D− while D+ still had two physical islands. The solver used 0.16 mm copper on both new USB routes despite the requested 0.28 mm width and 0.16 mm pair gap. It put 16.228 mm of D− on inner1 and 13.695 mm on inner2. The USB link requires a controlled pair and a continuous adjacent reference. A top-only, 0.28 mm minimum-width comparison exhausted its pathing iterations.

The four winding nets routed from clean placement in 8.649 s. Segments neck below 0.45 mm. The thirteen-net stage completed in 48.527 s. Its CAM spacing findings both involve the same A_DRV_PLUS via at (−1.632189, −12.931220) mm. Its clearance to U_DRV.VBB1 is 0.081233 mm and its clearance to R_SA.pin1 is 0.115004 mm against 0.15 mm required. One PD_VBUS centerline reaches Y = −15.75 mm beyond the −15.70 mm board edge. The native SRJ has the true square outline plus padded bounds extending to ±17.2 mm. The saved inputs include a clean outer-layer comparison and the next-stage 57-net request using the 13-net power result as preloaded copper. Kelvin return performance, motor trace necks, USB impedance, drill spacing and reference continuity still require qualification.

## Replay

From the repository's `studies/nema14-jst` directory, use the project's locked dependencies. The example reruns the same 13-net request at effort 1 with the recorded 80-second bound. Each case's exact budget and effort are in [results.json](results.json). The runner saves its phase history and returns the actual output SRJ when the solver completes.

~~~sh
study=experiments/compact-autorouter
out=$(mktemp -d)
python "$study/replay.py" clean-windings input "$out/input.srj.json"
bun "$study/route.ts" "$out/input.srj.json" "$out/rerun" 80 1
python "$study/replay.py" clean-windings output "$out/recorded.srj.json"
~~~

To reproduce a measured candidate, build the indicated control from its TSX and apply the recorded board delta. The helper checks the control, archive and candidate SHA-256 values. A failed design gate is a measurement in these experiments. Inspect its JSON report even when the check returns nonzero.

~~~sh
bun experiments/compact-locality-routing/build.ts "$out/control.json"
python "$study/replay.py" usb board "$out/usb.json" --control "$out/control.json"
python scripts/inspect-copper.py "$out/usb.json" "$out/native.json" --development-clearance
python mechanical/compact/check-cam-export.py "$out/plots" --board "$out/usb.json" --report-only --require-clean-silkscreen --measure-single-sided-power
~~~

[Download the exact router requests, emitted route data, board deltas and native, KiCad and Gerber measurements](routing-evidence.zip). The archive manifest records a SHA-256 for each included member. Use this folder for review. The active TSX build does not import the experimental copper.

## Continued routing and clearance repairs

On the clean placement, two corrections to the routed PD_VBUS escapes removed all 11 KiCad copper-to-edge findings at the authored 0.25 mm rule. Moving a same-net drill also removed the drill-to-drill finding. All thirteen requested power and motor nets still have physical continuity, with zero shorts in the native and plotted copper. The remaining two plotted gaps are 0.0812 mm to U_DRV.VBB1 and 0.1150 mm to R_SA.pin1, both at the A_DRV_PLUS via near (−1.6322, −12.9312) mm. That via accounts for the remaining KiCad copper clearance and two hole-clearance findings. Some winding copper still falls below 0.45 mm.

The staged solver reached 36 connected nets on the clean placement, with 53 native short pairs and three shorted groups in the Gerbers. Registering each previously confirmed plated barrel on all four layers yielded another candidate with 35 connected nets and three plotted shorted groups. Preloaded trace IDs survived stages in which their physical geometry changed. On the original 50-net control, transferring only the new flash or USB traces produced 51 connected nets in each case, but each introduced one plotted shorted group. The active board continues to use the checked control copper.

[Download the continued route history, board deltas, KiCad reports and Gerber measurements](continued-routing.zip). [See the numeric comparison and per-stage elapsed times](continued-results.json). Use the same replay commands above with `clean-second-edge`, `clean-bank-06`, `clean-plated-08`, `flash-new-only` or `usb-new-only`. The measured board representation for a staged bank includes its proven plated transitions. The exact unmodified solver requests and responses for these banks are in the archive under `solver-history/`.

## Repaired power stage and fixed-copper limits

The updated 13-net stage replaces the offending A_DRV_PLUS barrel with a 0.45 mm pad and 0.30 mm drill at (1.35215, −13.81991) mm. The 3.711 mm escape runs at 0.45 mm to the existing driver-side transition using top and inner2. Both plotted gaps and both KiCad hole-clearance findings are resolved. Selecting complete, clear indicator branches from the banked solver output brings the independent build to 14/70 connected nets and 234 KiCad opens. With the same coordinates and drills, 27.398 mm of power and sense traces were widened. A total of 33.213 mm in the screened power and sense nets remains below 0.45 mm. The widened stage has zero native shorts, zero plotted shorted groups, zero native or plotted copper-spacing violations and 116 KiCad footprint-library findings. The clean stage has no ground plane or validated USB return.

On the active 50-net control, twenty single-layer router requests emitted three branches. KiCad opens dropped from 60 to 57 when all three were added, but the Gerbers contained two shorted groups. The proposed 0.25 mm ground branches would make the signal wiring the only return for the two shunts. The IOVDD22 bypass crossed SWCLK at the microcontroller, including when widened to 0.25 mm. Spot checks found no qualifying two-via escape at those endpoints under the search limits. Reducing the full fixed-copper request from 96,195 to 7,254 redundant and retained obstacle identifiers kept every obstacle, requested connection owner and pin, but still produced no solution before process termination. The checked active board retains its original copper.

[Download the repaired routes, replay data and raw measurements](repaired-routing.zip). [See the full width, connectivity and DRC comparison](repair-results.json). Use `clean-width` with the replay helper to recreate the 14-net board.


## Locked-copper replay and power routing

The updated board brings DATA_VBUS from the USB-C inlet and ESD bypass to the input diode and voltage divider. The 3.3 V regulator also reaches the buzzer clamp and phase-A current amplifier supply. Nine additional 0.25 mm traces and six 0.45/0.30 mm vias reduce refilled KiCad unconnected items from 60 to 57 on the same placement. Native copper and Gerber readback both count 50 of 70 complete nets, zero shorts and zero copper-spacing violations. The DATA_VBUS pin at the status LED remains open. The 46.907 mm data-port supply route still needs an operating voltage-drop check.

Capacity Autorouter 0.0.1169 was installed separately. The version-only replay took the archived 60-join request byte for byte at effort 2 with a 120-second limit. It reported the blocked V3V3 connection between IOVDD42 and its bypass after 6.317 seconds at 546,484 KiB peak RSS. The corresponding 0.0.958 process exited 137 without a result. On the tiled request at effort 1 with an 80-second limit, 0.0.1169 was killed with signal 9 after 31.124 seconds at 1,893,236 KiB. With 325 owned paths explicitly fixed, 170 retained four-layer barrels and 133 protected reference areas, it reported two unreachable 1.1 V escapes after 15.542 seconds. None of these three runs produced copper for independent DRC. The project's dependency lockfile remains at its existing versions.

A separate local Freerouting 2.6.0 comparison retained the 734 KiCad segments and 170 barrels. Raw exchange outputs were rebuilt in tscircuit and checked. The first 25 segments reduced the secondary router's unrouted count but left all 60 KiCad opens. A broader trial exposed a useful DATA_VBUS connection and left an isolated ground-fill island. The active layout uses the corrected route and protected 3.3 V connections. The archived active Gerbers and drills are development measurements.

[Machine-readable comparison, memory, failed connections and physical checks](locked-power-results.json) · [Exact requests, routing sessions, measured plots and SHA-256 manifest](locked-power-evidence.zip)

To rerun the version comparison, install the pinned solver in a temporary directory and copy the archived runner there. The example uses the project's Bun executable. The monitor recorded peak RSS with wait4 and a 2,553,204 KiB ceiling. The regular source build and board snapshot checks reproduce the active layout.

~~~sh
study=experiments/compact-autorouter
tmp=$(mktemp -d)
unzip -q "$study/locked-power-evidence.zip" -d "$tmp"
npm install --prefix "$tmp/capacity" --no-save --no-package-lock --ignore-scripts @tscircuit/capacity-autorouter@0.0.1169
bun "$tmp/capacity/route.ts" "$tmp/capacity/fixed/input.srj.json" "$tmp/fixed-replay" 120 2
bun "$tmp/capacity/route.ts" "$tmp/capacity/immutable/input.srj.json" "$tmp/tiled-replay" 80 1
bun "$tmp/capacity/route.ts" "$tmp/capacity/owned/input.srj.json" "$tmp/owned-replay" 120 2
~~~
