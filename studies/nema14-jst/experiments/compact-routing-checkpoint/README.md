# NEMA14 JST compact routing checkpoint

From `studies/nema14-jst`, run `bun run compact:routing-review board.circuit.json`. This reconstructs the 31.4 mm development board from the controller TSX and verified placement, checks the placement digest, and attaches the saved copper. The installed motor uses a conditional rear fixture. The supplier drawing verifies the shaft-side threads.

The control has 63 of 70 nets connected and 15 KiCad unconnected items. The seven open nets are DATA_VBUS, DIR, QSPI_SD0, USB_DM, USB_DP, V3V3 and VREF. Native geometry and Gerber readback find zero shorts and zero copper-clearance violations. All 4,523 nonrouting records match the mechanically verified source, carrying forward its 37 closed-lid motion checks. The assembly has 96 fitted parts on top. The bottom carries seven test points and the DNP encoder.

The 3.3 V via at C_USB moved 0.160 mm. The plotted drill now clears the top mask opening by 0.095 mm and paste by 0.176 mm. The two remaining exposed top bores in the control are under U_DRV.EP. The auxiliary review Gerber marks their exact plotted drill centers. All 260 through vias match 0.30 mm plotted drills and have at least 0.45 mm nominal lands on all four layers. The local verification used KiCad 10.0.8 with a fresh zone refill.

The `--conditional-fill` board connects 64 of 70 nets. Fresh KiCad zone refill and DRC report 10 unconnected items. The regulator feeds the flash VCC pin, the flash-select pull-up, the temperature sensor and its bypass, and RP2040 C_IO42. The status LED receives DATA_VBUS. The open nets are DIR, QSPI_SD0, USB_DM, USB_DP, V3V3 and VREF. Four loads still need 3.3 V, giving five V3V3 terminal groups.

A 0.785 mm top trace, 0.30 mm wide, now powers the temperature sensor. The voltage-monitor divider retains the same resistor, pad and ADC assignments. Its original through via moves to R_VM_L pin 1. A 0.16 mm first-inner segment connects it to the existing divider branch. All 4,523 non-routing records match the prior checkpoint, including placement, schematic and assembly. The flash exposed-pad and USB bypass ground lengths remain 0.792 mm and 1.079 mm from pad centre to barrel centre.

Independent native copper and Gerber readback preserve every previous terminal join. At sampled widths of 0, 0.20, 0.30, 0.45, 0.60 and 1.00 mm the first-inner ground copper and its combination with the top retain every previously connected pair among 55 ground barrels. All 264 through vias have matching 0.30 mm plotted drills and at least 0.45 mm lands on all four layers. Six top bores meet mask openings at the driver thermal pad (two), R_FLASH_CS, C_IO42, D_STATUS and R_VM_L. The R_VM_L drill is fully inside the top opening and overlaps 83.9% of its drill area with paste. The six plotted positions are in `process/conditional-fill.json`. Selective fill, planar copper caps and stencil acceptance remain open.

Both USB data lines still require completed coupled routing and stack-specific impedance verification. Shunt-return corridor and thermal checks, stencil and via-process acceptance remain open. Rear attachment, anchored lead slack and connector handling require first-article measurement. This development checkpoint has no fabrication approval.

### USB and flash breakout trial

Rebuild the isolated board with `python experiments/compact-routing-checkpoint/trials/replay.py usb-flash-breakout /tmp/usb-flash.circuit.json` from the study directory. The previous `dir-breakout` board remains the 67/70 control. The trial moves the USB protector, its two series resistors and two MCU bypass capacitors. It reroutes their copper and the adjacent flash breakout. Both complete USB data nets now connect through opposite protector pads. Native copper, manufacturing plots and a refilled KiCad 10.0.8 board find only two open nets, DIR and VREF, and zero shorts. All 32 USB segments have full-width first-inner ground beneath them. Differential impedance remains unverified.

The six original top mask bore exposures remain under review. All 270 through-vias have at least 0.45 mm lands and 0.30 mm drills, with full nominal rings in all four plots. No new mask bore exposure was accepted.

The first USB and flash trial is available as `usb-flash-initial`. Its first-inner ground retained 1,326/1,378, 903/946 and 204/329 original barrel pairs at 0.45, 0.60 and 1.00 mm. The intermediate `usb-flash-vias` moves the QSPI_SD3, V3V3 and flash ground vias together. Their new centres in PCB coordinates are (13.5000, 2.6450), (12.5450, 2.6450) and (13.0225, 2.1525) mm. Five adjoining traces terminate at the moved barrels.

Fresh Gerbers retain all 1,378 original pairs at 0.45 mm and all 946 at 0.60 mm. All three narrower screens pass. At 1.00 mm this intermediate trial retained 204/329 pairs.

The current `usb-flash-breakout` also moves the PD_GOOD via from (−3.240, 13.500) to (−3.445, 13.270) mm and reroutes the adjoining first- and second-inner tracks. The motor phase trace, motor via, board placements and USB data traces keep their previous geometry. This reopens the passage between the power-good and phase vias. Fresh plots retain **304/329** original pairs at 1.00 mm on the first inner layer and when including the top layer. All 25 missing pairs share the flash ground via, `compact_routed_via_101`. All reviewed pairs at 0.00–0.60 mm pass.

DIR and VREF remain open. Differential impedance, the top mask exposures and fabrication process remain under review, along with physical motor and harness fit. The ground-width and electrical release gates remain active. The 67-net control is `dir-breakout`.
