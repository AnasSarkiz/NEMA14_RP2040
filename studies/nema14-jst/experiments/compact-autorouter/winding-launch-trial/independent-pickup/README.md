# NEMA14 JST phase-B winding and independent shunt pickup

The trial connects 53 of 70 nets. Refilled KiCad reports 41 unconnected items. The control connects 52 of 70 nets with 44 unconnected items. One previously complete connection, the phase-B amplifier output to its ADC filter, opens in this trial. The accepted board remains the control.

[Actual copper comparison](winding.svg) · [Measured results](results.json) · [Replay copper, checks, Gerbers and drills](routing-review.zip)

| Measurement | Prior winding trial | This trial |
| --- | ---: | ---: |
| Phase-B power route, 0.45 mm wide | 70.983 mm | 40.445 mm |
| Phase-B power layer changes | 11 | 4 |
| Phase-B negative sense copper shared outside the shunt land | 0.337081 mm² | 0.000000 mm² |
| Physical nets joined | 52 / 70 | 53 / 70 |
| KiCad unconnected items | 44 | 41 |

[Top PCB SVG](top.svg) · [Motor assembly and exact trial copper](motor-routing.png)

## Electrical result

The new 0.20 mm negative sense trace runs 9.747 mm from the shunt to the amplifier with two layer changes. Removing the actual shunt pad disconnects the amplifier input from the winding. The phase-A positive pickup passes the same physical test. The other two power-to-sense pickups remain open. The 0.60 mm phase-B ground escape from the earlier trial remains in place.

The shortened winding displaced four original segments on the temperature bus, sleep and blue LED nets. All their original terminal groups are joined in the native and plotted copper. A local reroute of a red LED trace restored the driver enable connection. The pull-up once again joins the established 3.3 V group. Its 0.16 mm branch is 50.78 mm long. The driver enable branch uses four added through vias over 33.37 mm. These lengths and the two dangling track ends and one dangling via still merit review.

Capacity Autorouter 0.0.1169 received 21 requests around 386 saved paths, including the USB pair, motor, shunts and MCU supply. The port-point solver exhausted its iterations after 11.81 s. Total runtime including setup was 12.12 s and peak resident memory was 912,852 KiB. It produced no routed output. The final geometry comes from repairs after that run. The archive includes the exact router input, terminal failure record and repair copper.

## Remaining placement constraint

The open I_B_RAW connection runs from U_IB.OUT to R_IB.pin1. Reusing the control trace crosses the relocated data-diode anode, winding copper and sleep copper. On the copper before driver-enable repair, the filter pad reaches one region on each signal layer with the USB and current-return ground guards applied. A 0.065 mm search with digital traces eligible to move still found no route. A separate 0.04 mm resistor-position scan on the final copper found 553 poses within the existing 12 mm amplifier and 2 mm filter-capacitor limits. None reached both sides. A 0.06 mm scan moving both filter passives also found no combination under the documented direct-top ADC constraint. These are bounded searches. A revised escape for the filter or a change to the adjacent conductors needs its own physical connectivity and clearance check.

A follow-up retained all original drilled barrels and compared subsets of eleven crossed digital traces. Two groups of four allowed an amplifier route on the 0.065 mm grid. The shorter route was 39.71 mm with seven new vias versus 17.99 mm and no vias on the control. Its closest coplanar edge spacing to the screened winding and switch tracks was 0.897 mm. The component placement and all four Kelvin tests stayed the same.

Three of the four displaced digital branches could be restored directly. The fourth ran to SCL on the underside DNP encoder. One tested clock repair connected the encoder but split U_MCU.GPIO9 from the driver SLEEP group. Its independent plots showed 53 complete nets and 212 matched 0.30 mm vias. Refilled KiCad reported 41 open items, two dangling tracks, three dangling vias, seven silkscreen overlaps and zero copper-clearance violations. A second clock repair preserved SLEEP and split the buzzer pull-down. A 0.065 mm top-only scan found no legal pull-down pose with direct paths to the MOSFET and a grounded via. Neither alternative replaces the selected trial. The interaction to resolve is the clock escape under the encoder and its crossing of SLEEP or the buzzer gate. The [alternative copper and comparisons](output-corridor-review.zip) include both cases.

The open nets include two USB data nets, motor outputs, ground, RP2040 supplies and the phase-B sense output. All 15 currently routed USB segments project over plotted ground. The pair still requires complete routing and stackup impedance verification.

## Manufacturing and enclosure checks

Native polygons, independent Gerber readback and refilled KiCad found zero shorts or copper-clearance violations. All 203 through vias have matching 0.30 mm plated drills and full nominal copper rings on each of the four layers. The minimum land is 0.45 mm. KiCad also reports seven silkscreen overlaps and 116 footprint-library warnings.

All 96 fitted components are on top. The underside has a DNP encoder and seven bare test points. The stencil contains 355 top and zero bottom apertures. All 59 placement targets pass. Native component, courtyard, hole, pad, CAD and source records match the preceding mechanically checked trial. Its 4,560 component-pair bounds checks and 37 closed-case service sweeps therefore apply to this copper revision. WAGO parity covers 106 references and the approved connector substitution. Physical plug and harness fit, motor rear threads, fabricator stack and assembly process remain unverified.

## Replay

Use the compact control at c0a5c9eed65bc73eaf7ec79f071b98898e911b9d and the existing single-sided placement build. Unpack the archive and place its source files in studies/nema14-jst/experiments/joint-bank-local. Build its placement with build.ts. Pass the control Circuit JSON, new placement, routing/completed-copper.json and an output path to attach.ts. The SHA-256 of the emitted board is recorded in results.json. Run the archived route.ts with Capacity Autorouter 0.0.1169 and the pinned request using the invocation below.

```sh
bun routing/route.ts routing/router-input.srj.json router 100 2
```

The plotted files are development evidence. Fabrication release remains blocked.
