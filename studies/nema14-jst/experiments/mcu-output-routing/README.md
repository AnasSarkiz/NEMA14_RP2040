# NEMA14 JST MCU supply routing

The RP2040 IOVDD22 pin and its local bypass C_IO22 now reach the buck output. The 0.25 mm feed is 27.382 mm long, uses two new 0.45/0.30 mm through vias and joins the existing power copper at via 162. The output remains reachable from that barrel with the feedback pad, feedback barrel 142 and both feedback segments 238/239 excluded. A shorter trial terminating at the feedback pad was discarded.

| Measured item | Previous MCU bypass checkpoint | Power-feed candidate |
| --- | ---: | ---: |
| Fully connected nets, native and Gerber | 54 / 70 | 54 / 70 |
| 3.3 V terminal islands in plotted copper | 17 | 16 |
| Unconnected items in refilled KiCad | 38 | 37 |
| Native and plotted shorted net groups | 0 | 0 |
| Native and named plotted copper clearance errors | 0 | 0 |
| Through vias, all with 0.30 mm drills | 210 | 212 |

The [top SVG](top.svg), [bottom SVG](bottom.svg) and [motor assembly view with top copper](motor-routing.png) show the candidate. The assembly uses the existing motor and harness envelopes and the conditional rear fixture. The 31.4 mm PCB, 35 mm case, two PCB holes and all fitted part positions match the previous board. All 96 fitted parts are on top. The underside carries the DNP encoder footprint and seven bare test pads. The plotted stencil has 355 top apertures and zero bottom apertures. The WAGO part and pin comparison and mechanical measurements for these positions are in the [placement checkpoint](../mcu-probe-routing/).

## Return paths and release checks

All 212 via drills align with their specified centres and have complete nominal lands on all four plots. The minimum designed land is 0.45 mm. The native copper and plots preserve the reviewed terminal groups, including the new connection from the inductor to IOVDD22. KiCad also reports 116 footprint-library notices. The two coarse matchpack overlap messages are present on both builds. The established fitted-body check measures a 0.522 mm minimum gap across 4,560 pairs. The 59 placement-locality checks pass.

The inner1 route removes 6.845 mm² of ground. All six ground-width comparisons from 0 to 1.0 mm retain every previously linked ground-barrel pair. All 15 previously routed USB segments retain ground across their full widths. The new opening passes beneath 1.141 mm of the green LED trace and 1.129 mm of top-side ground trace. LED switching return and EMI remain review items. A local attempt preserving the LED projection lost ground-width coverage elsewhere. The existing placement checkpoint remains available for comparison. USB impedance, incomplete motor and shunt paths, other open power and signal paths, rear mounting and the production process remain open.

## Coordinated autorouter result

Capacity Autorouter 0.0.1169 received sixteen joins for USB data, motor windings, shunt sensing, regulator output and the four traces released for restoration. The input retained 410 fixed routes. Two top DATA_PRESENT branches, the inner2 temperature clock and a local 3.3 V segment were eligible to reroute. All four remain intact in the measured power-feed candidate. The solver stopped in the static reachability check for C_VREG_OUT.pin2 to C_USB.pin2. It produced no routed output. Elapsed time was 5.19 seconds and peak memory was 542,924 KiB.

A 0.05 mm placement scan screened both capacitor lands, four rotations, component courtyards and the regulator's 3.5 mm locality limit. With the neighboring components fixed it found one legal capacitor pose, with neither terminal reaching its required top copper at 0.25 mm. Temporarily vacating R_DM or R_DP opened ten or two dual-access capacitor poses respectively. Neither resistor had a replacement pose meeting its 3 mm locality and copper/courtyard clearances. Releasing any one of six nearby passives in addition did not furnish a replacement in the sampled poses. These bounds apply to this grid and placement. A coordinated rearrangement around the MCU USB and regulator pins, or a new inner-layer escape with preserved reference copper, still needs a measured solution.

From the study directory, run `bun run compact:mcu-output /tmp/nema14-jst-output.json`. The exact Circuit JSON SHA-256 is `36b38512ca40ebc748814c01f64c0f87f76c0d2c5f6c413385c04518b6f8f7f7`. The [review archive](routing-review.zip) contains the fresh Gerbers, drills, verification reports, placement trials, exact router input and solver runner. In an isolated Bun project with `@tscircuit/capacity-autorouter@0.0.1169`, replay the saved input with `bun route.ts input.srj.json router 100 2`. The [measurements](review.json) bind the review to the source build. This candidate is for development review.
