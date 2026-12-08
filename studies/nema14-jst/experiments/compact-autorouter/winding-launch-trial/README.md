# NEMA14 JST winding routing trial

The active board remains at 52 of 70 connected nets, with 44 unconnected KiCad items. This folder records an isolated attempt to route the motor, USB, sense and MCU power branches together.

| Copper checked | Connected nets | KiCad opens | Previously connected terminals lost |
| --- | ---: | ---: | --- |
| Accepted board | 52/70 | 44 | None |
| Two driver exits and JST phase-B exit | 51/70 | 47 | Motor bypass ground, ground test point and phase-A amplifier output |
| Phase-A exit and JST exit with returns restored | 52/70 | 44 | None. The new winding stubs end at vias. |
| Full driver-to-phase-A shunt connection | 52/70 | 44 | Red status transistor pin 1 |

The last trial connects A4988 OUT1A to the current shunt through 3.415 mm of 0.45 mm copper on top, inner2 and top. Two 0.45/0.30 mm barrels carry this branch. Removing the shunt pad from the measured copper graph disconnects the amplifier from the winding, and the pickup shares zero copper area with the power branch outside the land. Gerber/Excellon readback found zero shorts and zero named-copper clearance errors. All 185 via drills matched, with 185 complete rings on each copper layer. KiCad reported one dangling via and 116 existing library warnings. The red indicator is open, so this trial stays isolated.

The two winding exits fit 0.842 mm apart. None of 46 sampled compatible pairs also provided a new barrel or surface return for either the unchanged motor capacitor or ground test point in the screened area. Turning C_VM from 270° to 90° at the same center supports new positive and ground paths. Restoring the original ground probe requires giving back the second driver exit in this repair. The JST positive exit can coexist with its neighboring amplifier output using a 5.657 mm top/inner2 repair. The complete phase-A trial retains the original JST and amplifier copper.

A 0.45/0.30 mm indicator via centered at (−1.5267, −14.2730) mm clears the mask and nearby drills. It conflicts with VM_SENSE on inner2 and the 0.45 mm LOGIC_IN rail on the bottom. The sense detour grows from 10.560 to 12.313 mm. The indicator can reach its existing copper through that site with both traces lifted. The tested rail detours between the original terminals failed at full width, including the sampled top/inner2/bottom layer transitions. These geometric bounds apply to the saved trial placement and copper. Reopening the power corridor or relocating the transistor together with its neighboring components is still required for this arrangement.

## Replay and scope

The schematic component, port, net and trace records match the accepted control byte-for-byte after JSON serialization. All 96 fitted components remain on top. Both shunt ground requests use 0.60 mm width and target driver ground pins. Full power-return qualification still requires the separate exposed-pad topology check.

The ZIP contains the exact SRJ request, solver status, TSX placement overrides, trial copper, native and refilled KiCad reports, plotted phase-A Gerbers and drills, the independent copper readback and the earlier comparison reports. The manifest gives SHA-256 for every payload. The last source-model change is a single top-side capacitor rotation. The trial uses the accepted board BOM, logical nets, port coordinates, enclosure and bottom-side DNP/measurement design. Mechanical first-article and motor rear mounting verification are open.

Run the bundled router entry point with the project Bun toolchain and an isolated installation of `@tscircuit/capacity-autorouter@0.0.1169`.

```sh
bun route.ts input.srj.json router 100 2
```

The saved run attempted 20 requested branches around 376 fixed paths. It stopped in the port-point pathing solver after 9.17 seconds and produced no routed output. The phase-A results are from the explicitly stored manual repairs. To rebuild that board, place the bundled TSX files under `studies/nema14-jst/experiments/motor-winding-local/` in a checkout of the control commit. Build the accepted board with `experiments/compact-locality-routing/build.ts`, build the isolated placement with `motor-winding-local/build.ts`, then run its `attach.ts` with the accepted board, isolated placement, bundled `current-copper.json`, and an output Circuit JSON path. Compare the output digest with `results.json`. The standalone copper, CAM, KiCad and critical-path reports distinguish connected local copper from fabrication acceptance.
