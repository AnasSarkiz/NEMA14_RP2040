# NEMA14 JST USB routing and winding placement

The routing input is the 31.4 mm compact NEMA14 JST at abbacf94. The regional run did not close either USB data net. The U_ESD bypass is connected on this board. Its plotted supply path is 4.651 mm with two layer transitions and the ground path is 1.194 mm on top.

## USB pair geometry

The two parallel traces across the ESD footprint are 2.298 mm long and 0.200 mm wide, with 1.700 mm between copper edges. A 2D odd-mode electrostatic model of an ideal, uniform soldermask-coated top pair over continuous inner1 ground gives the following nominal results.

| Four-layer stack | Existing spacing | Trial width / gap | Trial differential impedance | Clear width including 0.15 mm each side | Longest sampled straight within existing copper |
| --- | ---: | --- | ---: | ---: | ---: |
| JLC04161H-2116 | 95.6 Ω | 0.170 / 0.180 mm | 90.4 Ω | 0.820 mm | 0.583 mm |
| JLC04161H-7628 | 128.0 Ω | 0.265 / 0.180 mm | 90.2 Ω | 1.010 mm | 0.211 mm |

The region is the convex hull of the ten USB connector, ESD and resistor land centers, expanded by 0.35 mm. The sweep samples four directions at 0.025 mm offsets, retains both USB nets and all other copper, and verifies the actual width of both lanes over the reference plane. It measures space between existing conductors. A connected differential channel requires coordinated routing between terminals. The impedance calculation excludes lands, bends, neighboring copper, stack tolerances and cable transitions. Both stacks are evaluation options. [Fabricator stack dimensions](https://jlcpcb.com/impedance) · [Manufacturer impedance calculator](https://jlcpcb.com/pcb-impedance-calculator)

## Regional router result

The replay releases selected copper in the measured paths. It removes the J_DATA duplicate D− branch, two local ground traces at C_IO1 and C_IO49, two V1V1 traces near C_DV50 and a ground via. The precise removal is 17 KiCad segments and one via. Freerouting 2.6.0 completed in 36.8 s with 641236 KiB peak child RSS and preserved the other fixed copper. KiCad read back four D−, four V1V1 and 26 ground segments, all at 0.170 mm, with zero new vias and no D+ segments. Every net had the same open-item count as the control. The power and ground widths also fall below their requested 0.25 and 0.45 mm classes. The routing output is an experiment. Both USB nets and end-to-end 90 Ω qualification remain open.

## Phase A winding trial

At a 0.05 mm grid and four rotations the winding trial admitted 14 possible C_VM and seven Q_STATUS_R positions individually when layer transitions were available. All 98 combinations overlap. Freeing one more component at a time yielded no three-part solution in seven searches. Moving Q_STATUS_G yielded 420 nonoverlapping capacitor/switch pairs. Moving C_BUCK_IN yielded 2,370,361, but neither of its two locally reachable positions could coexist with those pairs. These counts apply to the sampled fixed surroundings and constraints.

## Replay

The archive contains the routed DSN request, session, project, original-rule KiCad readback, clipped copper geometry, section solver, route/placement measurements and per-file checksums. From its usb directory, run the commands below with Python, NumPy, SciPy and Shapely 2. The first command takes the copper.json from the named baseline.

```sh
python screen.py /path/to/abbacf94/copper.json section-recomputed.json
python corridor.py local-copper.json.gz corridor-recomputed.json
```

The exact Java invocation is in regional-router/invocation.json. Use the included trial.dsn and trial.kicad_pro for replay and validation.kicad_pro for KiCad DRC.

[Measurements](study.json) · [Inputs, outputs, geometry checks and routing session](replay.zip)
