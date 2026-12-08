# NEMA14 JST coordinated critical routing

The accepted compact board remains at 52 of 70 physically connected nets. The coordinated tscircuit pass stopped before producing routed copper. A subsequent manual repair connected the RP2040 regulator output to its capacitor, but split five of the control board’s previously connected terminal groups. Both trials remain isolated from the active board source.

| Independent measurement | Accepted board | Autorouter input placement | Isolated manual repair |
|---|---:|---:|---:|
| Physically connected nets out of 70 | 52 | 51 | 50 |
| KiCad unconnected items after refill | 45 | 49 | 52 |
| Plotted short groups / copper-clearance findings | 0 / 0 | 0 / 0 | 0 / 0 |
| Previously connected terminal groups split | 0 | 3 | 5 |
| Plated vias, minimum 0.45 mm land and 0.30 mm drill | 183 | 183 | 185 |
| Top / bottom paste apertures | 355 / 0 | 355 / 0 | 355 / 0 |

The tests compare 115 original physical terminal groups across 70 nets. All three boards passed the 96-part top-only population and source-pin checks. The optional encoder and seven test points remain on the bottom. The repair retained ground beneath the 12 remaining modeled USB segments. The control has 17 such segments. USB connectivity, impedance and current-return qualification remain open. [Full measurements](results.json)

## Coordinated pass

The native TSX trial exchanged the DVDD50 bypass capacitor and positive USB series resistor positions. Both stayed on top and passed the same 59 placement targets and native courtyard checks. Seven local copper sections were reopened. A 3.3 V barrel shifted 0.0224 mm with its two connected traces. The trial retained all 183 barrels and 373 fixed trace objects. Connector locations, screw geometry and the enclosure sources are common to the two placements. The reroute has no prototype or physical assembly verification.

Capacity Autorouter 0.0.1169 received 23 two-terminal requests in one run. They cover USB data and its displaced MCU branch, winding outputs and returns, shunt pickups and grounds, and RP2040 supply and bypass connections. The single-hop ESD-to-resistor pair used a provisional 0.170 mm trace and 0.180 mm gap. Motor power used 0.45 mm traces. The input retains each native barrel, layer assignment and pad identity. Via-in-pad, blind or buried vias, and jumpers were disabled. Receiver checks must still verify widths, USB reference, shunt pickup, mask and copper geometry on any solver output.

The solver failed its static reachability precheck at C_VREG_OUT.pin1 to U_MCU.VREG_OUT after 3.88 seconds wall time and 439824 KiB peak RSS. This was a reported geometry failure before timeout. No routed SRJ was emitted. The native and CAM figures for the input placement describe its seven lifted sections and shifted barrel. [Exact request, response, reviewed copper, plots and checks](routing-review.zip)

## Manual repair and remaining conflict

At 0.25 mm trace width and 0.15 mm nominal foreign-copper clearance, neither regulator terminal could reach a normal masked barrel at the input placement. Reopening the MCU-to-resistor D− trace exposed a 0.02174 mm² legal via-center region at the MCU. At the capacitor, none of the 11 nearby copper features opened a site individually or in pairs. Five separate neighboring-footprint removal screens also failed with the existing copper held fixed.

Exchanging C_VREG_OUT with C_ADC, releasing the two displaced ADC capacitor leads and reopening that D− trace exposed a second landing. Native TSX placement again passed all 59 locality targets. A 0.25 mm trace runs 2.135 mm on top from the regulator, 3.559 mm on the bottom and 1.529 mm on top to the capacitor. The independent Gerber readback found both top pads joined to their respective plated annuli and both annuli on the same bottom copper region. The two 0.30 mm drills match those locations in Excellon. These are two electrical layer transitions on an otherwise top-assembled board. [Copper comparison](regulator.svg)

The repair split previous GND, V3V3, V1V1, MCU_DP and MCU_DM terminal groups. KiCad also found one dangling track and one dangling via in addition to the existing 116 footprint-library warnings. The escape opens a regulator connection at the cost of the native USB series paths and local supply joins. Restoring both USB series paths with a continuous reference, the ADC capacitor feeds and the DVDD50 bypass is a prerequisite for using it. The motor winding and shunt routes also remain open.

## Replay

Extract the archive into a separate working directory. SHA256.json fingerprints every other member. The input and router response use the same 0.0.1169 solver binary as the earlier single-hop checks. Run the saved route.ts with Bun 1.4.2 and an isolated installation of @tscircuit/capacity-autorouter@0.0.1169.

```sh
bun route.ts input.srj.json replay 100 2
```

The original run additionally enforced an OS-level network block and a 1,500,000 KiB memory ceiling. The command writes replay.status.json and writes an output SRJ only on success. To rebuild either board, copy the adjacent compact-locality-routing build.ts into a separate sibling experiment folder with the matching positions.json and copper.json from the archive, then run the build with the project’s locked dependencies. The board fingerprints in results.json distinguish both trials from the accepted board. The plots in this archive are for engineering review.
