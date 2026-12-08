# NEMA14 JST compact winding and encoder routing

The [MCU bypass and debug routing checkpoint](../mcu-probe-routing/) preserves the measured terminal groups and includes the updated bottom SWCLK test-point coordinate.

This source builds the 31.4 × 31.4 mm board with 54 of 70 nets physically joined. Native and independent Gerber checks preserve every joined terminal group from the clean 52-net control. Refilled KiCad reports 40 unconnected items. Fabrication remains on hold.

[Top PCB SVG](top.svg) · [Motor and enclosure alongside the exact top copper](motor-routing.png) · [Measured results](review.json) · [Development Gerbers, drills, bottom SVG and full reports](manufacturing-review.zip)

| Physical check | Clean control | Preceding winding trial | This board |
| --- | ---: | ---: | ---: |
| Complete nets | 52 / 70 | 53 / 70 | 54 / 70 |
| KiCad unconnected items | 44 | 41 | 40 |
| Previously joined terminal groups split | 0 | 1 | 0 |
| KiCad copper-clearance findings | 0 | 0 | 0 |
| Dangling tracks / vias | 0 / 0 | 2 / 1 | 0 / 0 |
| Silkscreen overlaps | 0 | 7 | 0 |

## Winding and measurement circuit

The phase-B winding runs 40.445 mm at 0.45 mm width with four layer changes. The 9.747 mm negative Kelvin branch joins winding copper at the actual shunt land. A physical cut of that land opens the measurement connection. The phase-A positive pickup passes the same test. Both measure zero shared copper outside the shunt pad. The other two winding pickups remain open.

The amplifier output, encoder clock, driver sleep input and buzzer pull-down now connect together with their respective original terminals. The amplifier output has 36.784 mm of 0.16 mm routing and six through vias. On the control it had 17.990 mm on top with zero vias. Its closest coplanar winding or switching trace is 0.897 mm away. Current accuracy and noise remain unverified.

A 13.425 mm inner1 sleep trace joins two existing barrels. The isolation slot removes 5.957 mm² of ground. It preserves the ground previously present under the protected USB and current paths, including a 28.072 mm² window reserved for the unfinished USB pair. The first bridge narrowed three 1.0 mm ground connections. The final geometry protects those connections. Independent plotted readback retained every previously connected ground-barrel pair at all six widths screened from 0 to 1.0 mm. This two-dimensional width test does not measure impedance or return current. All 15 existing USB segments retain their plotted adjacent ground.

A 0.769 mm, 0.30 mm wide connection now runs from the 3.3 V via centre directly to C_ENCODER.pin1. Removing an apparent dangling end without replacing this connection had split the rail. A redundant through via and reset trace end were removed. The source keeps the R_SB supplier outline on the assembly drawing; the final stencil and legend are checked from the plots.

## Assembly and fabrication checks

The frozen NEMA14 WAGO comparison passes for all 106 references and numbered mating contacts with the documented connector substitutions and encoder-capacitor DNP assignments. All 106 schematic symbols have distinct component boxes across seven sheets. All 96 fitted components are on top. The bottom carries the DNP encoder and seven bare test points. The plots contain 355 top paste openings, zero bottom paste openings and all protected bottom marks.

All 210 nominal through-via drills measure 0.30 mm in Excellon and match their PCB coordinates. The minimum land is 0.45 mm. The readback finds all 210 nominal rings on each of the four layers. Native and plotted copper report zero shorts and clearance violations. Refilled KiCad's 116 footprint-library warnings remain open.

Source-level component, CAD, courtyard and hole records match the mechanically checked placement. All 59 electrical locality targets pass. Across 4,560 fitted-body pairs the minimum modeled gap is 0.522 mm. All 37 closed-case connector sweeps clear. The model retains the 35 mm exterior, two PCB holes and four diagonal screws. Rear motor threads and physical kit fit remain first-article checks.

## Remaining electrical work

The 16 open nets include both USB data signals, motor outputs, driver control lines, ground and RP2040 supplies. The board has two of four independently verified shunt pickups. The USB pair needs full routing and a qualified stackup. Fabrication process, stencil, first-article fit and functional electrical tests also remain open.

At 0.24 mm width, neither RP2040 power pad DVDD23 or IOVDD22 nor its local bypass capacitor reaches a regular-via pocket with existing neighbouring copper fixed. Moving only the two capacitors produced no valid pair on a 0.035 mm position grid. Reopening R_XOUT and its attached traces yielded 120 clear positions for C_DV23 and 160 for C_IO22 individually. None of the capacitor pairs fit together. Altering the clock area requires checking the crystal and its return as a group.

### Coordinated MCU supply experiment

The fixed crystal, damping resistor and load capacitors can stay in place for a broader bypass-placement search. Reopening the single top SWCLK escape in addition to the two capacitor ground traces produced 23,193 pairs of capacitor positions that clear the fixed parts and copper. Reopening SWDIO alone produced none. These counts screen footprint space and each land’s individual access. They do not establish that two full-width power routes, their returns and SWCLK can coexist. The direct-top test could not construct both bypass routes at the original capacitor positions.

Capacity Autorouter 0.0.1169 then received seven real joins covering both RP2040 supply feeds, both local bypasses, both ground returns and the displaced debug clock. The request retained 406 fixed copper paths and 444 inner1 reference-protection strips. The port-point solver reported no path for the core bypass and supply connection after 4.14 s of solver time. The monitored process used 581,276 KiB peak resident memory and took 4.41 s overall. It produced no routed copper. The 54-net board remains the measured checkpoint. The [exact router input, output status, opened traces and placement screens](mcu-supply-routing.zip) can be replayed with the archived runner and pinned package.

## Rebuild

From studies/nema14-jst, install the frozen dependencies and run the following command with Bun 1.4.2.

~~~sh
bun run compact:guarded-winding /tmp/nema14-jst-guarded.json
~~~

The builder invokes the existing board, schematic, single-sided stencil and placement logic. It applies the saved traces and plane only when the native routing-input digest matches. An isolated replay of the source produced the exact SHA-256 in review.json. The hosted checkpoint rebuilds the board and checks its copper against the control terminal groups. The manufacturing review archive contains the refilled KiCad report, native and CAM results, and a SHA-256 manifest for its contents.

## RP2040 bypass and debug-clock comparison

The [top-copper comparison](mcu-bypass-comparison.svg) shows why the 54-net checkpoint is retained. Shifting only R_XOUT from (−0.345, 3.380) to (−0.545, 3.380) mm allowed two 0.24 mm bypasses to reach DVDD23 and IOVDD22. Their lengths are 2.100 and 1.930 mm. Both capacitor grounds reach the existing ground barrel on 0.25 mm traces. The two supply islands still need their rail feeds.

| Measurement | Retained board | Isolated trial |
| --- | ---: | ---: |
| Native and plotted complete nets | 54/70 | 53/70 |
| Refilled KiCad unconnected items | 40 | 39 |
| Native and plotted shorts | 0 | 0 |
| Native and measured plotted clearance failures | 0 | 0 |
| Dangling vias reported by KiCad | 0 | 1 |

The old SWCLK escape crosses the added supply routes. Native continuity and Gerber readback both show the lost connection between U_MCU.SWCLK and TP_SWCLK. Moving the resistor leaves 0.630 mm to its nearest modeled body. All 59 placement targets pass. Every source and schematic record matches the retained board. Both boards have 210 through vias with 0.30 mm drills and at least 0.45 mm lands.

With those four new traces fixed, the SWCLK pad has zero reachable area for a regular masked through via in the local screen. Temporarily removing the ground barrel at (3.745, 1.655) mm and its two tracks opens a 2.818 mm top escape to a proposed clock barrel. That displaces the grounds of the MCU and the optional bottom encoder’s DIR pin. The local search found no replacement ground barrel or direct clock reconnection on inner2 or bottom. Both grounds and the debug path must be preserved before adopting this placement.

The [rejected trial and independent reports](mcu-bypass-trial.zip) include its exact route patch, native and plotted continuity, and refilled KiCad DRC. From the extracted archive, run `python3 replay.py /path/to/guarded-winding-routing /tmp/mcu-bypass-trial.json` with the project dependencies and Bun 1.4.2 on PATH. The replay checks the emitted board against SHA-256 `e4bf5bc02c0e5f167e4d9470a547413a1c410e13cf9958a64e08c494d6634a1e`.
