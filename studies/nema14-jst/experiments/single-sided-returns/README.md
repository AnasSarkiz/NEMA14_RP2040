# NEMA14 JST motor sense return experiment

Both resistor ground terminals reach the A4988 exposed pad on separate 0.60 mm paths. Phase A measures 3.242 mm and phase B measures 2.819 mm against the 5 mm routing target. Each path starts on top, uses a 0.45 mm pad / 0.30 mm through via to reach inner1, and ends at a second via inside the driver exposed pad. Both strips meet the surrounding ground plane inside the exposed-pad outline. The measured area of each strip shared with the plane outside that outline is zero. [Path and copper measurements](results.json)

The trial rotates R_SA and R_SB by 180° and reroutes the affected parts of ENABLE_N, BUZZER_SINK, PD_GOOD, BOOT_PAD and VM_SENSE. The opposite resistor terminals then measure 5.278 mm and 5.412 mm to the driver sense pins against a 4 mm placement target. Electrical placement falls from 46 to 44 of 59 targets. These distances still require a placement change. The default board retains its original resistor orientations. [Active board artwork](../../mechanical/compact/single-sided.md)

The native and plotted board has 31 complete nets and 39 open. All previously verified terminal groups remain connected. Plotted copper has zero shorts and zero violations at the 0.15 mm spacing screen. All 131 drills measure 0.30 mm and all 524 via rings passed readback. Refilled KiCad found 110 unconnected items and 116 supplier-library warnings. All 96 fitted components remain on top, and the bottom stencil is empty. Kelvin pickup continuity, the USB pair, power delivery and fabrication qualification remain open.

## Two conditional fill positions

The two driver vias are the only via drills exposed by the top solder mask. The review overlay marks exactly two plated drills and clears every other plated or nonplated opening. Ring-edge separation from plotted top paste measures 0.1073 mm on phase A and 0.1109 mm on phase B. Hole-edge separation is 0.1823 mm and 0.1859 mm respectively. These are nominal distances in the Gerbers. [Drill and paste readback](overlay/fill-readback.json) · [Review overlay](overlay/sk.gbr)

Draft process remark for engineering review only. Selectively epoxy-fill and planar copper-cap the two exposed-pad through vias marked on the auxiliary sk layer. Confirm the chosen four-layer stack, pressed thickness, 0.075 mm nominal annulus, drill registration, cap flatness, stencil and assembly process on the exact final files. The active board has its own copper and drill coordinates. [Gerber preparation guidance](https://jlcpcb.com/help/article/gerber-files-preparation)

## Reproduce

Use the study directory at this experiment's commit. The build checks the active copper fingerprint, renders the two resistor rotations through native TSX and verifies the exact checked board digest. Its routing changes are in candidate.json. The release configuration continues to build the default board.

~~~sh
trial=experiments/single-sided-returns
out=$(mktemp -d)
bun "$trial/build.ts" "$out/trial.circuit.json"
python mechanical/compact/check-single-sided.py "$out/trial.circuit.json"
python scripts/inspect-copper.py "$out/trial.circuit.json" "$out/copper.json" --development-clearance --preserve-joins mechanical/compact/single-sided-connected.json
python mechanical/compact/check-cam-export.py "$out/plots" --board "$out/trial.circuit.json" --report-only --require-clean-silkscreen --preserve-joins mechanical/compact/single-sided-connected.json
python "$trial/check-paths.py" "$out/trial.circuit.json" "$out/paths.json"
python "$trial/check-fill.py" "$out/trial.circuit.json" "$out/plots" "$out/review"
~~~

The full critical-path command writes the measured return results and reports the remaining Kelvin failure.

~~~sh
python scripts/check-critical-paths.py "$out/trial.circuit.json" "$out/critical.json" "$trial/reservation.json" --routed
~~~
