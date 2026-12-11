# NEMA14 JST phase-B winding and ground return

This isolated trial connects the phase-B winding from R_SHUNT_B.pin2 to J_MOTOR.B_PLUS and connects R_SB.pin2 to the motor-driver ground. The accepted board and the trial each have 52 of 70 physically complete nets and 44 unconnected KiCad items. A_DRV_PLUS and B_PLUS become complete. ENABLE_N and I_B_RAW open, and an existing V3V3 terminal group splits. The accepted board remains the working control.

[Winding and Kelvin copper drawing](winding.svg) · [Measurements](results.json) · [Replay, Gerber and drill review archive](routing-review.zip)

## What the copper shows

- The 0.60 mm phase-B ground trace runs 1.771 mm to an existing 0.60 mm land with a 0.30 mm drill. Independent Gerber readback connects the shunt return, driver GND and exposed pad. The refilled inner1 plane covers the entire relocated return land and exposed pad. Current capacity across the entire return path remains unqualified.
- The 0.45 mm winding route is 70.983 mm long across eleven layer changes, including both end escapes. The plotted winding, its JST contact and the negative amplifier input share a continuous conductor. The first 68.346 mm route crossed a nonplated USB locating hole. Including those holes on every layer eliminated both reported KiCad hole-clearance violations.
- Removing the actual shunt land in the connectivity model leaves the negative amplifier pickup tied to the winding. The two traces share 0.337081 mm² outside the land. The candidate fails four-wire sensing. The earlier short phase-A driver route retains its independent positive pickup.
- With a 0.153 mm copper separation outside the shunt, the phase-B pickup can reach one local top region. The amplifier input can reach three regions, one on each signal layer. The two sets do not intersect. Thirty-two sampled paired escapes and individual trial releases of RUN and STATUS_B_C did not produce independent pickup copper. The four-part move leaves U_IB fixed. Repositioning the amplifier or making a direct approach to its input from a different side of the shunt is the next placement decision. A completed power and sense route must pass the shunt-pad removal check.

## Placement and routing

The trial moves the two phase-B resistors, the data-input diode and the enable pull-up. R_ENABLE moves 19.84 mm to the USB edge. The temperature data via moves 0.727 mm and the debug clock via 0.212 mm. The existing positive-current amplifier breakout near the JST was restored before winding routing.

Capacity Autorouter 0.0.1169 received 23 coordinated USB, motor, MCU power and restoration requests around 374 fixed paths. Ninety-two inner1 obstacle strips protect ground beneath critical copper. The solver exhausted its port-point iterations after 13.57 s, with 977,716 KiB peak resident memory. It produced no output copper. The stored post-router trial uses explicit geometric repairs.

The independent native geometry tests and refilled KiCad report zero shorts and track, drill, edge or keepout clearance errors on the final trial. There are 198 matching through drills at 0.30 mm, with a minimum 0.45 mm land and 198 complete copper rings on each layer. KiCad still reports seven silkscreen overlaps, one dangling track, one dangling via and 116 footprint-library warnings. The 15 currently routed USB segments retain plotted ground reference. Full USB routing and stackup verification remain open.

The WAGO check covers 106 references and mating contacts with the approved connector and DNP substitutions. All 96 fitted parts are on top. The optional bottom encoder is DNP and the seven underside test points are bare. The plots contain 355 top paste apertures and zero bottom apertures. All 59 placement targets and 37 closed-case service sweeps pass. The minimum gap among the 4,560 fitted-component bounding-box pairs is 0.522 mm. Physical connector fit and motor rear threads remain first-article checks.

## Reproduction

The archive includes the exact router input, versioned copper for the seed and final board, TSX placement sources, the solver's failure record, KiCad and native reports, plotted files and an independently checked SHA-256 manifest. Use the accepted routing source at c0a5c9eed65bc73eaf7ec79f071b98898e911b9d. Build its compact-locality-routing board. Place the three tsx files in studies/nema14-jst/experiments/joint-bank-local and build its placement. Run attach.ts with the accepted board, the new placement, measured-copper.json and an output Circuit JSON path. Compare the digest with results.json. To replay the coordinated request, run the bundled route.ts with Capacity Autorouter 0.0.1169:

```sh
bun route.ts input.srj.json router 100 2
```

The archive is development evidence. Electrical and fabrication release gates remain open.
