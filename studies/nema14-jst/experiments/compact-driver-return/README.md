# NEMA14 JST phase B motor-current return trial

The new path runs from the grounded terminal of R_SB to the A4988 exposed pad. It reuses the existing ground via at the shunt, moves its center 0.289 mm and adds a plated via inside the driver pad. Component positions, nets and the assembly stay fixed. This trial is separate from the active copper and manufacturing outputs.

| Measurement | Conditional layout |
| --- | --- |
| Copper width on top and inner1 | 0.60 mm |
| Top segment from shunt center | 0.7210 mm |
| Inner1 segment between barrels | 4.2275 mm |
| Sum in the board plane | 4.9485 mm |
| Remaining nominal allowance against the project's 5 mm target | 0.0515 mm |
| Pad and drill on both return barrels | 0.45 and 0.30 mm |
| Nominal annular ring | 0.075 mm |
| Best result sampled with both barrels at 0.60 mm diameter | 5.1924 mm |

The lengths exclude vertical travel through the barrels. The 5 mm target is a project criterion. Allegro specifies a short, thick return to the ground under the device. Resistance, inductance and heating at motor current depend on the actual layer stack and plating. [A4988 datasheet, Layout](https://www.allegromicro.com/-/media/files/datasheets/a4988-datasheet.pdf#page=12)

The independent geometry and Gerber checks found 70 connected terminal nets, 336 assigned terminals and zero shorts or clearance violations. All 228 through drills had four complete nominal copper rings. The top and inner1 Gerbers covered the designed trace footprints after subtraction of drilled areas, using 0.000002 mm for contour rounding. Refilled KiCad reported 417 warnings, zero errors and zero unconnected items. The phase A shunt remains on the bottom and still needs its own short return. The total copper length alone does not qualify either phase.

**Fabrication decision remains open.** The native check flags the hole in U_DRV.EP. The Gerber mask check independently finds the entire hole inside the exposed top land. The nearest top paste aperture is only 0.0740 mm from the hole edge. Selective fill, planar copper cap, plating and stencil registration need process-specific acceptance before use. The standard tented-via checks remain enabled on the active board. [Via covering options](https://jlcpcb.com/help/article/pcb-via-covering)

## Reproduce the measured board

Use the [pinned baseline](https://github.com/AnasSarkiz/NEMA14_RP2040/tree/dd7693ca19b82044c626920717cd8ee0233bfccc/studies/nema14-jst) in a separate checkout. From that study directory, run the following with a fresh destination path. The builder checks the original board digest, replays the active copper byte for byte, applies the trial and verifies the resulting digest before writing it.

```sh
bun experiments/compact-driver-return/build.ts /tmp/conditional-phase-b.circuit.json
```

[Measured copper, mask, stencil and drill results](./results.json)
