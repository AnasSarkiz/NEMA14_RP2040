# NEMA14 JST regulator output capacitor trial

The trial connects the RP2040 regulator output to both DVDD50 and its output capacitor. It also disconnects the fitted ADC bypass capacitor from ground. The accepted NEMA14 JST copper and placement remain at the preceding development checkpoint.

| Check | Accepted board | Isolated trial |
|---|---:|---:|
| Fully connected nets | 52 of 70 | 52 of 70 |
| Separate 1.1 V terminal groups | 4 | 3 |
| KiCad unconnected items after zone refill | 44 | 43 |
| Previously joined terminal groups split | 0 | 1 |
| Native and plotted shorts / copper-clearance violations | 0 / 0 | 0 / 0 |
| Through vias with a 0.30 mm drill and at least a 0.45 mm pad | 184 | 186 |
| Plotted top / bottom paste apertures | 355 / 0 | 355 / 0 |

C_VREG_OUT exchanges sites with C_ADC. The regulator branch uses 1.024 mm on top, 5.006 mm on inner2 and 1.315 mm on top at the capacitor. Gerber readback places each terminal on the same top copper region as its respective annulus and both annuli on one continuous inner2 copper region. Excellon records the two 0.30 mm drills at (7.4750, 1.6783) and (10.2095, −1.3421) mm. The bottom LED_B trace retains its original endpoints and width and grows by 0.133 mm. The output capacitor also connects to ground. These measurements establish physical connectivity. The length and layer changes still require a regulator-loop review.

C_ADC.pin1 reaches the main 3.3 V supply. Its ground land, C_ADC.pin2, becomes isolated. A 0.870 mm top connection to C_VREG_OUT.pin2 would recover ground but crosses the existing VM_SENSE path. With that ground connection present, the local 3.3 V feed obstructs the alternate path to the original VM_SENSE via. A simultaneous search over 21 screened capacitor poses did not preserve all three connections. The temperature pull-up and both MCU USB series branches retain their physical joins.

A separate offline Capacity Autorouter 0.0.1169 pass on the accepted board submitted the remaining 17 critical branches with 376 owned traces fixed. The known inaccessible output-capacitor branch was left open in this diagnostic. The solver passed topology planning and exhausted its port-pathing iterations after 8.49 seconds, using 825,252 KiB peak memory. It emitted no routed board. The isolated regulator route described above was then built from explicit copper coordinates.

[Exact measurements](results.json) · [Saved request, solver response, native placement and copper, layer plots, Excellon and refilled KiCad DRC](trial-review.zip)
