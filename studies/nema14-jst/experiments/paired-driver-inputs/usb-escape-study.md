# NEMA14 JST USB pair escape

The current phase-B board remains at 56/70 physically connected nets. Its hosted phase-B winding, independent sense and ground-return checks passed, as did closed-case connector access. The overall electrical release is still blocked. [Hosted run on the exact board commit](https://github.com/AnasSarkiz/NEMA14_RP2040/actions/runs/48209937134)

Moving only the top-side C_IO49 capacitor from X = 11.30 to 11.45 mm, keeping Y = 3.80 mm, opened the first candidate corridor between the two nearby MCU bypass capacitors. A source rebuild preserved all components and nets. The shifted ground stub terminates at the original barrel. All 59 locality targets passed. Native copper, refilled KiCad and plotted Gerbers reported zero shorts or clearance errors on the placement-only trial, with the same 14 open nets and 31 KiCad unconnected items. The capacitor's supply pin already occupied a separate V3V3 island; the trial did not repair that supply.

### Actual router result

Capacity Autorouter 0.0.1169 received two real two-terminal connections, U_ESD.DP2 to R_DP.pin2 and U_ESD.DM2 to R_DM.pin2. The request retained 54 immutable top trace sections in an 8.25 × 9.45 mm window and 101 obstacles, including the reservation of all lower routing layers. Screening targets were 0.170 mm width, 0.180 mm edge gap, 0.25 mm length tolerance and 1.5 mm maximum uncoupled length from the existing JLC04161H-2116 study. Stackup and impedance remain unqualified.

| Check | Result |
| --- | --- |
| Solver completion | Both paths emitted in 8.93 s, 434,800 KiB peak observed RSS |
| Actual width | 0.160 mm on both traces |
| Actual lengths | D+ 2.406 mm, D− 6.599 mm, a 4.193 mm mismatch |
| Off-layer routing | D− used 1.397 mm on reserved inner1 and two 0.45/0.30 mm through vias |
| Closest top-side edge gap between returned paths | 0.266 mm |
| Integrated native copper | 9 shorts and 20 clearance findings |
| Refilled KiCad | 6 shorting items, 8 clearances, 6 solder-mask bridges, 3 hole-clearance findings, 29 unconnected items and 116 library notices |
| Independent Gerber readback | One shorted group containing BUZZER_SINK, DATA_VBUS, GND, QSPI_SCLK, USB_DM and USB_DP. The nearest clearance to V1V1 was 0.011605 mm. |

The native trial makes the returned layer changes with real through barrels and overlays its copper on the full saved board. All other original paths and the ground artwork remain in place. The router's success flag does not establish electrical continuity between the intended terminals when several unrelated nets short together. A second run projected the same occupied top copper and through-barrel obstacles onto a one-layer computational window and set a 0.170 mm minimum trace width. It stopped at port-point pathing after 5.78 s and 381,440 KiB, without a completed route.

### Local obstruction

On the control, the closest gap between eligible centerline regions for the coupled pair was 0.434 mm between C_IO49.pin1 and C_DV50.pin1. Removing top traces alone left the gap. The 0.150 mm capacitor move improved the pair-centerline screen, but did not create a complete top-side D− route. In the shifted layout, the closest D− regions are 0.973 mm apart in the local window.

The ground via at (10.137, 5.846) mm serves both C_IO1 and C_DV50. Its 0.35 mm and 0.25 mm top traces and its barrel jointly block the D− approach beside the ESD package. Testing every subset showed that releasing all three opened an individually legal, ground-referenced D− path. D+ was individually reachable as well. Trying five nearby shared-via locations and testing separate return routes for the two capacitors did not produce both a clear data path and restored bypasses. Rotating U_ESD 180° put the D+ exit behind its own ground land and the nearby DATA_VBUS via. Individual reachability does not prove a coupled pair.

Any continuation in this area needs to place the two bypass returns together with the ESD fanout. The phase-B PCB and its enclosure remain the verified baseline. The public tscircuit release predates this study.

[Download both requests, pinned runner, raw solver output, measurement tables and native/KiCad/Gerber checks](usb-escape-study.zip). To replay, extract the archive, run `npm ci` in `router/`, then `bun trace-checkpoint-dec8.ts ../moved-capacitor/input.srj.json pair 80 2`. Substitute `physical-top-projection` for the top-only comparison.
