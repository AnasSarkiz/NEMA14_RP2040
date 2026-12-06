# NEMA14 JST USB routing trial

This is the historical first escape trial. To reproduce its frozen control, check out [the exact source commit](https://github.com/AnasSarkiz/NEMA14_RP2040/tree/39b33cf3e29ab3e19b88d1572f2b1c839f2ec913). The [current compact board](../../mechanical/compact/motor-routing.md) incorporates the three placements and additional copper.


The trial moves U_ESD, R_DP and R_DM to the underside of the existing 31.4 mm board. Both connector-to-protector branches reach their physical lands and both reversible receptacle contact ties conduct. A top-layer detour preserves the complete SLEEP net. The build removes the superseded USB copper and two traces that ended on the former protector ground land. The default board retains 40 connected nets. This trial connects 39 and remains separate while the downstream data and ground paths are rebuilt.

| Manhattan pad distance | Default | Trial | Target |
|---|---:|---:|---:|
| J_DATA.DP1 to U_ESD.DP1 | 34.905 mm | 3.534 mm | 7 mm |
| J_DATA.DM1 to U_ESD.DM1 | 32.505 mm | 3.484 mm | 7 mm |
| MCU USB_DP to R_DP.pin1 | 15.567 mm | 1.147 mm | 3 mm |
| MCU USB_DM to R_DM.pin1 | 4.322 mm | 2.108 mm | 3 mm |

The new 0.16 mm traces run 4.5709 mm on DP and 3.6251 mm on DM, measured along the track centerlines and excluding the via barrels. Each branch uses one 0.60/0.30 mm through via. Both U_ESD output lands and both resistor-to-MCU connections still need copper. Inner1 supplies full-width ground under 10 of 18 checked top segments. Inner2 supplies it under none of the three checked bottom segments. Coupling, skew and impedance require a continuous reference and an accepted stackup. [Coordinates and paths](geometry.json) · [Measured results](results.json)

The native placement check gives only the existing 0.72 mm overhang on each USB shell. The assembly with the fitted supplier meshes passes the board, cover, screw and motor-envelope intersection tests and all 37 connector-motion sweeps. Motor rear attachment remains conditional. The two fitted-body pairs mentioned by the schematic layout engine are separated in the physical board model.

From the study root, run the following with the project dependencies installed. Use a new destination for each build. Set `NEMA14_GEOMETRY_PYTHON` to the Python interpreter containing Shapely if it differs from `python3`.

```sh
bun experiments/compact-usb-escape/build.ts /tmp/nema14-usb-trial
python3 scripts/inspect-copper.py /tmp/nema14-usb-trial/board.circuit.json /tmp/nema14-usb-trial/copper.json --development-clearance
python3 scripts/measure-locality.py /tmp/nema14-usb-trial/board.circuit.json /tmp/nema14-usb-trial/locality.json
python3 scripts/check-critical-paths.py /tmp/nema14-usb-trial/board.circuit.json /tmp/nema14-usb-trial/critical.json --routed
```

The frozen control and saved copper are checked before applying the three alternate placements. Native source and schematic records are regenerated before attaching the reviewed tracks. Full continuity, electrical locality and critical-path release checks remain open.
