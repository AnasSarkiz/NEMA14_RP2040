# NEMA14 JST power crossover review

The accepted board connects 52 of 70 nets and has 44 unconnected items after KiCad refills its zones. Both development trials restore the red status connection and connect the phase-A winding to its shunt, bringing the count to 53 of 70 and 43 unconnected KiCad items. All previously joined terminal groups remain intact. The 3.415 mm phase-A power path is 0.45 mm wide. The Kelvin pickup reaches its shunt at the actual land and shares zero measured copper area with the power path outside the land.

| Measurement | Shorter crossover | Sense traces protected |
| --- | ---: | ---: |
| LOGIC_IN length between retained vias | 20.610 mm | 23.572 mm |
| Length on inner1 ground layer | 9.121 mm | 12.083 mm |
| Ground coverage lost beneath top SENSE2 trace | 0.924 mm | 0 mm |
| Ground lost beneath U_DRV exposed pad | 0.815 mm² | 0 mm² |
| Ground lost beneath R_SB phase-B return land | 0 mm² | 0.613 mm² |
| Ground coverage lost beneath ENABLE_N trace | 0 mm | 1.060 mm |

Coverage comes from the plotted inner1 Gerber with polarity and drill holes applied. Both trials retain one plated-via-connected ground region. This check measures copper geometry. Current distribution, thermal performance and USB impedance remain open. Both trials remain isolated from the accepted design.

The 0.45 mm power rail and the red indicator compete for the same passage. Reserving the ground behind the analog and driver lands forces the screened rail into a 91.92 mm detour with ten extra transitions. In the signal layers a 0.916 mm segment of I_A_RAW near (9.43, −9.34) mm obstructs an inner2 corridor. Lifting that segment for a geometry experiment allowed an 80.49 mm rail with nine transitions. Restoring the amplifier route and shortening the rail would be necessary to accept that arrangement. A coordinated change to the buck input and driver return placement is warranted before more winding escapes.

## Board and assembly

Each trial has zero native and plotted shorts or clearance errors and zero KiCad copper-rule errors. KiCad also reports 116 library warnings. All 187 plated vias have a 0.30 mm drill and at least a 0.45 mm land. Gerber readback finds 187 complete annuli on each of four copper layers, 355 top paste apertures, zero bottom paste apertures, and grounded reference beneath all 15 existing USB segments. USB routing is incomplete.

The schematic component, port, net and trace records match the accepted board. All 96 fitted components are on top. The optional bottom encoder remains DNP and the seven underside test points are bare. All 59 placement targets pass. The model screens 4,560 pairs of fitted bodies, with a minimum gap of 0.522 mm, and 37 connector-motion cases against the closed, fastened enclosure with zero modeled intersection volume. Plug tolerances, anchored lead behavior and the motor rear attachment require physical verification.

[PCB top, sense-trace-protected trial](pcb-top.svg) · [Assembly view](assembly.png) · [Download the 3D assembly GLB](assembly-model.zip) · [Driver-area comparison](crossover-comparison.svg) · [Numerical results](results.json)

## Replay

The [review archive](routing-review.zip) includes both saved copper sets, board placement/build sources, native copper checks, refilled KiCad reports, plotted Gerbers and Excellons, independent plot readbacks, the measured plane comparison, and screening evidence. Each archive has a SHA-256 manifest. These plots are for design review.

Use the accepted copper commit c0a5c9eed65bc73eaf7ec79f071b98898e911b9d and build the control board with the project's compact-locality-routing build.ts. Under studies/nema14-jst/experiments/motor-winding-local place the three bundled tsx/ files. Build the trial placement with build.ts, then run attach.ts with four arguments in order: accepted board, trial placement, selected trial copper.json, and output Circuit JSON. Verify its SHA-256 in results.json. The prior [coordinated autorouter request and outcome](../README.md) and this crossover repair are separate stages.
