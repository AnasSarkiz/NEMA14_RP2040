# NEMA14 JST autorouter comparison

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
