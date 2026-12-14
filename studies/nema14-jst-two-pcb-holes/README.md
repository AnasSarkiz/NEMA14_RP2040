# NEMA14 JST Two PCB Holes: USB-C symmetry (work in progress)

**Status: NOT ROUTED, NOT DRC-CLEAN, NOT FOR FABRICATION.** This branch holds a placement decision and a partly re-routed checkpoint. Nothing here has been published as a tscircuit package.

Baseline: `@tsci/AnasSarkiz.nema14-jst` 0.1.4, copied byte-for-byte into `baseline/` (272 vias, 70/70 nets, 31.4 × 31.4 mm, holes at (+13, −13) and (−13, +13)). In the 0.1.4 file, native `@tscircuit/checks` reports 16 traces inside the 3.2 mm-radius screw keepouts, 5 vias in pads, and 2 ports that are joined by pour rather than by a trace (`artifacts/drc-baseline.json`).

![Before and after, top view, USB edge at the bottom](artifacts/before-after-top.png)

## Placement

| | 0.1.4 | This branch |
|---|---:|---:|
| DATA centre (x) | +10.35 mm | **+9.15 mm** |
| POWER centre (x) | −4.75 mm | −4.75 mm (unchanged) |
| Centre spacing | 15.10 mm | 13.90 mm |
| Nominal gap between two 10.5 mm plugs | 4.60 mm | 3.40 mm |
| Offset of the port pair from board centre | 2.80 mm | 2.20 mm |

Exact moves are in `placement.json`. C_IO10, R_REF_L and R_STATUS_PD_R are stacked vertically in the 1.2 mm channel that remains between D_TVS and DATA. R_PG, R_BUZZER_PD and R_USB_SENSE_L move into the 1.37 mm strip that DATA frees at the +X edge (left when looking into the ports). Every other part stays where it was.

### Why this position
* **Full symmetry is impossible with this bolt pattern.** With a 3.0 mm plug gap, symmetric ports sit at ±6.75 mm. At −6.75 mm the POWER receptacle overlaps the Ø5.8 mm column at (−13, +13) by 1.58 mm. In 0.1.4, POWER already clears that column by only 0.43 mm. Both diagonals put one through-PCB column in a corner on the port edge.
* **DATA does not move further.** A 3.0 mm gap plus about 0.2 mm of lateral play per plug requires at least 13.9 mm between centres.
* **A −1.0 mm shift is not used.** Once components must clear the Ø5.8 mm boss by 0.3 mm (`search.py`, the same as the existing 3.2 mm-radius keepout), no legal spot is left for R_PG (0603) anywhere on the board. At −1.2 mm the freed +X strip fits it.

## Update 3: R_PG changed to 0402, DATA shifted −1.0 mm (current checkpoint)
* **R_PG footprint:** changed from 0603 (C25804) to 0402 (C25744, 10 kΩ ±1%, JLCPCB Basic). The same part is already used nine times on this board. Its live stock was not checked.
* **Port geometry:** DATA centre at x = +9.35. The centres are 14.10 mm apart, which leaves a 3.60 mm nominal gap between two 10.5 mm plugs. The port pair is 2.30 mm off the board centre, down from 2.80 mm.
* **Placement:** C_IO10, R_REF_L and R_STATUS_PD_R are stacked in the inter-port column at x = 3.47. R_BUZZER_PD, R_PG and R_USB_SENSE_L sit in the +X strip at x = 15.13.
* **Checkpoint `artifacts/wip-not-routed.circuit.json`:** no new copper below 0.15 mm. **Five signal nets are still split:** LED_B, DATA_CC1, DATA_VBUS, I_B_RAW and DATA_PRESENT. The J_DATA shell GND also stays split until inner1 is re-poured.
* **Why they are still split:** the DATA pad row now sits 0.52 mm above the RP2040 top pin row. The only via sites left for LED_B lie under original pass-through copper (QSPI_SD2 and STEP on inner2, BUZZER_SINK on the bottom layer). Letting the router rip that copper disturbed QSPI_SS and LED_G, and they could not be restored, so that attempt was discarded.

## Copper status (update 2)
* `artifacts/wip-not-routed.circuit.json` has **0 new copper closer than 0.15 mm**, measured against every pad, hole, via and trace.
* **6 signal nets are still split:** DATA_CC1, USB_DM, LED_R, ENABLE_N, A_MINUS and BUZZER_GATE. The J_DATA shell GND is also still split until inner1 is re-poured.
* USB D+ is placed by hand: DP1 and DP2 join through a 0.17 mm jumper in the 0.48 mm channel under the pad row, then run straight to U_ESD DP2.
* The remaining connections go through `rr.py`, a grid router with exact clearance and priority-based rip-up. It no longer converges: the RP2040 top-row escapes, the inter-port column and the DATA pad row compete for the same few via sites with 0.45/0.3 mm vias and the 0.15 mm rule.

## Copper status (first checkpoint)
* 83 mm of conflicting copper was ripped up, the three internal J_DATA jumpers were moved with the connector, and five GND fanout vias were placed by hand. None is a via-in-pad.
* All other reconnection is routed with the installed `@tscircuit/capacity-autorouter` 0.0.1012 (`scripts/route_seq.mjs`): one connection at a time, inside a cropped window, with each finished route fed back in as an obstacle.
* In `artifacts/wip-not-routed.circuit.json`, **9 nets are still split** (DATA_CC1, DATA_VBUS, V3V3, DATA_PRESENT, LED_R, LED_B, VREF, BUZZER_GATE, plus the J_DATA GND shell until inner1 is re-poured). There are **51 clearances below 0.15 mm**, including a USB D+ trace that overlaps a D− pad by 0.008 mm. The router holds about 0.12 mm at its nominal margin, so the next pass uses a 0.19 mm margin and needs hand clean-up.
* The hardest area is the RP2040 top pin row: DATA's GND2 and VBUS1 pads now sit 0.52 mm above it. The PD_GOOD, STEP, LED_B and TEMP_SCL escapes go through a cleared pocket (x 2.3–5.6, y 7.5–8.5), which forces short reroutes of TEMP_SDA, ENABLE_N and I_B_RAW.
* `scripts/pour_edit.mjs` re-pours inner1 GND locally: 0.2 mm around other-net copper, 0.25 mm around holes, 0.245 mm edge setback, and islands are kept only if a GND via anchors them. It has been tested but is not yet applied to the checkpoint.

## Open before any release
1. Finish the 9 reconnections and clear every new clearance violation (0.15 mm rule, as in 0.1.4).
2. Apply the inner1 re-pour, then run native checks against the baseline counts with no new errors, 70/70 connectivity, and USB D+/D− routing plus ground reference.
3. Enclosure: the DATA opening must move 1.2 mm toward POWER, and the web between the openings loses 1.2 mm. Not yet checked against the two-piece STEP.
4. The two JST electrical fixes (via-in-pad removal, controlled 47 µF reservoir charging after 15 V PD), plus startup, inrush, handover, backfeed and thermal simulations and the JLCPCB stock check for 50–100 units.
5. KiCad DRC and an independent Gerber/drill readback of the same build, then tscircuit PCB and 3D viewer checks. KiCad is not available in the environment that produced this checkpoint.

## Reproduce
Python 3 (matplotlib only) and Bun with the tscircuit packages listed above. In order: `build_v2.py` (placement), then `rip.py`, `fanout.py`, `prune.py`, `pocket.py`, `srj.py`, `route_seq.mjs`, `merge.py`, `pour_edit.mjs`, and finally `drc.mjs`. Paths in the scripts point at the working directory used for this checkpoint.
