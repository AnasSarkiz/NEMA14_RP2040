# Phase-B motor current sensing

The compact draft has 13 open connections across 12 nets. This placement study targets the two open joins on B_DRV_PLUS. The separate power and Kelvin paths must both reach the driver-side shunt terminal. The original current-sense amplifier and shunt are present in the circuit.

## Why moving only the shunt fails

The project's placement check measures the sum of the absolute X and Y pad-center offsets. Each of the two distances to R_SHUNT_B pin 1 has an 8.000 mm limit.

| Pad | X (mm) | Y (mm) | Distance to current shunt pin 1 (mm) |
| --- | ---: | ---: | ---: |
| U_DRV pin 26, OUT2A | 4.057511 | −11.423001 | 7.865492 |
| R_SHUNT_B pin 1 | 6.750002 | −6.250000 | 0 |
| U_IB pin 2, IN_POS | −13.382637 | −1.544382 | 24.838257 |

The driver and amplifier pads are 27.318767 mm apart. Any shunt location must give distances that sum to at least 27.318767 mm. The two limits allow 16.000 mm in total. At least 11.318767 mm of combined driver and amplifier pad movement is necessary. Trace bends, a layer change, or rotating only the shunt cannot close this placement deficit. The calculation uses [the board and placement report at the measured commit](https://github.com/AnasSarkiz/NEMA14_RP2040/blob/cf04bf9c2fb26c1df9d96398d50c7767a77cd462/studies/nema14-jst/mechanical/compact/locality.json).

## Underside amplifier trial

The shunt, driver, downstream filter and all connectors retained their draft positions. Moving the INA240 to (13.215, −3.555) on the underside put IN_POS 7.021960 mm from shunt pin 1 and IN_NEG 4.371978 mm from pin 2. All eight pads of the native supplier footprint matched the KiCad trial to the six reported decimal places. Trial copper used existing through vias to carry SLEEP on inner2, with a 1.136 mm bottom approach. Subsequent traces rejoined the two 3.3 V pins locally and restored the ground connections. REF1 and VS still needed a connection to the board supply.

| Refilled KiCad 10.0.8 trial | Open joins | Short findings | Copper clearance findings | Mask bridges |
| --- | ---: | ---: | ---: | ---: |
| Unchanged compact board | 13 | 0 | 0 | 0 |
| Original copper after moving the amplifier to (13.110, −3.555) | 20 | 4 | 4 | 6 |
| Inner-layer SLEEP branch at (13.215, −3.555) | 20 | 1 | 0 | 1 |
| Bottom SLEEP approach revised | 20 | 0 | 0 | 0 |
| Supply pins joined and ground paths added | 17 | 0 | 0 | 0 |
| Ground restored at the previous amplifier site | 16 | 0 | 0 | 0 |

The final trial added three opens relative to the published board, one each on V3V3, I_B_RAW and B_PLUS. Both original B_DRV_PLUS joins also remained open. The public board and copper stayed at the control geometry.

The 1.6 mm board thickness and the supplier INA240 body were used in the enclosure check. Its closed 2,142-triangle mesh intersected the existing tray by **2.005472 mm³** beside the JST opening. The interference occupies X 13.800–14.715 mm, Y −6.500 to −1.500 mm and Z 5.100–6.300 mm in the assembly coordinate system. This rejects the tested underside position even if the three extra joins are subsequently routed. The tray, port bracing and public motor assembly retain their original geometry.

A second underside position at (9.855, −1.525), with fixed driver and shunt, cleared the modeled tray by 0.745 mm. Its lands encountered three existing vias on B_MINUS, QSPI_SS and V3V3 and three existing traces on DIR, SLEEP and STEP in the placement screen. This is a placement lead requiring copper rerouting, separate Kelvin verification and physical qualification.

An additional inboard search retained the exact shunt and found a position at (7.670, −3.520). The supplier mesh clears the tray by 2.930 mm. Its sense-pad distances are 6.901960 and 4.251978 mm. With the original tracks and barrels, KiCad reported 20 open joins, five shorts, three copper clearance findings and 14 mask bridges. The interfering signal groups are the A_MINUS via and copper on SLEEP and V1V1. This position remains a private routing experiment.

The electrical control uses the 0.0.284 exporter and the board's 0.25 mm copper-edge rule. Native board SHA-256 is `b23a453b7d401230e402ac27de1f2e9b16f5f68f94bbbf161e626811feda4a6d`. Supplier OBJ SHA-256 is `2299384de12bc8840655718ec32399565cc67fe7c9ce99237fa5bfe232b1a2c7`. DRC shorts and clearances describe the modeled copper. The fabrication and physical checks remain open.
