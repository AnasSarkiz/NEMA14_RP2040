# NEMA14 JST paired shunt return study

This study is pinned to the [paired-shunt experiment commit](https://github.com/AnasSarkiz/NEMA14_RP2040/tree/63ff41971fbe049537987498e34a6e36094e504e). To reproduce its measurements from a newer checkout, create an isolated checkout with `git worktree add --detach ../nema14-paired-shunt 63ff41971fbe049537987498e34a6e36094e504e` and run the commands below from its `studies/nema14-jst` directory. The build checks the exact baseline copper fingerprint.


Both A4988 current-sense resistors have a continuous path to the exposed pad in this isolated 31.4 mm board. Each path uses its own source and driver vias. Both use the inner1 ground plane. This study adds four plated through vias to the active board. All four drill openings intersect top paste. Their use depends on a qualified selective fill and planar copper cap process.

| Phase | Source pad center to source via | Inner1 copper | Planar total | Inner1 width |
| --- | ---: | ---: | ---: | ---: |
| A | 0.370 mm | 4.128 mm | 4.499 mm | 0.600 mm |
| B | 0.213 mm | 4.321 mm | 4.534 mm | 0.600 mm |

The Gerber copper covers the full specified width of each inner path. The two drawn strips have 1.071 mm between their nearest edges. Barrel travel adds to the tabulated planar lengths and depends on the manufacturing stack. Distribution of switching current in the common plane and thermal performance need hardware validation.

Seven local trace detours retain their existing terminal connections. The independent native and plotted checks found zero shorts or copper-spacing errors. Refilled KiCad DRC reported 60 unconnected items and 116 library warnings. Across the entire board, 50 of 70 nets are connected. The experiment has 173 plated vias, each with a 0.30 mm drill and a land of at least 0.45 mm. Readback verified 692 annular rings across four copper layers. The assembly has 96 fitted components on top, a DNP encoder and seven bare probes on the underside, and 355 top stencil openings.

## Manufacturing review

The auxiliary sk layer marks the following nominal plated drill centers. Each marker intersects exactly one plated hole and zero nonplated holes in the trial files. The A resistor drill is partially exposed by the top solder mask. The other three drill openings are fully exposed.

| Land | Excellon X (mm) | Excellon Y (mm) |
| --- | ---: | ---: |
| Phase A resistor ground | −1.115 | −14.710 |
| Driver exposed pad, phase A | −3.700 | −11.910 |
| Phase B resistor ground | −1.940 | −7.460 |
| Driver exposed pad, phase B | −4.360 | −10.375 |

**Draft manufacturing remark.** The auxiliary sk layer identifies four through vias for selective nonconductive epoxy fill and planar copper cap. Confirm the four-layer stack, finished drill and plating, allowed annular ring, solderable finish, cap flatness and stencil registration for the selected fabrication and assembly process. The fill overlay belongs to the candidate board fingerprint in measurements.json.

## Reproduce

From the NEMA14 JST study directory, use the project’s pinned dependencies and a fresh output directory. The replay checks the base copper fingerprint before applying its delta. It uses the existing compact TSX builder and verifies the generated board against the measured fingerprint. The active assembly preview remains available at the parent commit. [Interactive development preview](https://tscircuit.com/AnasSarkiz/nema14-jst?version=0.1.2-dev.14&package_release_id=bf8c7e68-b1a8-4bde-b316-7989f06049bf#3d)

~~~sh
trial=experiments/compact-paired-shunt-returns
out=$(mktemp -d)
python "$trial/build.py" "$out/board.json"
python scripts/inspect-copper.py "$out/board.json" "$out/native.json" --development-clearance --preserve-joins "$trial/retention.json"
python mechanical/compact/check-cam-export.py "$out/plots" --board "$out/board.json" --report-only --require-clean-silkscreen --measure-single-sided-power --preserve-joins "$trial/retention.json"
~~~

Export the generated board with the same project KiCad exporter used by the [compact routing study](../compact-locality-routing/README.md). Run KiCad DRC with zone refill and save the JSON result to the output directory as refilled.json. With the CAM and scikit-image dependencies installed, run the independent readback.

~~~sh
python "$trial/measure.py" "$out/board.json" "$out/native.json" "$out/plots" "$out/refilled.json" "$out/measurements.json"
~~~
