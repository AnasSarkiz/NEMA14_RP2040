# NEMA14 JST single-sided placement and routing

The compact 31.4 mm board has all 96 fitted components on top. Its underside contains the AS5600 encoder footprint marked do not place and seven exposed test pads. The two optional encoder capacitors are DNP on top. A manufacturing placement export contains exactly 96 top-side records. The exported stencil contains 355 top openings and zero bottom openings. All 106 WAGO reference designators and their physical pin functions were compared with the frozen inventory, including the approved connector substitutions. The side-entry motor JST pins 1 through 4 are A+, A−, B+ and B−.

[Checked placement file](top-placements.csv) · [Electrical and manufacturing readback](review.json)

## Routed development board

The source changes 86 top-side placements relative to the previous layout. Native pad measurements pass all 59 electrical distance targets. Independent native and Gerber geometry agree on **50 of 70 connected nets**, zero electrical shorts and zero copper clearance violations. The 180 plated vias have 0.30 mm drills and pads of at least 0.45 mm. All 720 annular rings were found across four copper layers. KiCad reports 50 unconnected items after refill and 116 library warnings. Nine conflicting top footprint outlines were retained on the assembly drawing. Both plotted legend layers pass.

The main regulator now feeds the RP2040 USB supply, ADC supply, regulator input and two I/O supply pins. The 0.301 mm top connection at IOVDD42 and 5.155 mm inner2 connection use a single added through via. A second branch reaches the flash bypass capacitor C_FLASH. The flash IC VCC pad remains isolated. Both routes are 0.25 mm wide. The closest new via ring is 0.051 mm from the top solder-mask opening and its drill clears the opening by 0.126 mm. These are nominal artwork measurements. The selected fabrication process still needs to establish mask registration margin. Native and Gerber measurements retain all prior joined contacts. The 3.3 V rail has 18 groups and ground has seven. [Exact branch lengths, via mask/drill and edge clearances](routing-checks.json).

The preceding checkpoint joined the regulator output to the phase A current-amplifier bypass C_IA and the unpopulated optional encoder bulk capacitor C_ENCODER_BULK. The two top fanouts measure 2.867 mm and 1.117 mm. The connecting 0.25 mm inner2 tracks measure 0.565 mm and 4.208 mm. Two new 0.45 mm through vias with 0.30 mm drills have full rings under solder mask on both faces. Ground remains at seven islands and the 3.3 V rail had 20 at that checkpoint. The amplifier bypass impedance and production registration margin still require qualification. [Plotted mask, drill, edge and copper measurements](routing-checks.json).

Three top-layer branches retain the full previous copper. Phase B current-amplifier supply U_IB.VS reaches an existing regulator-output via over 10.089 mm of 0.20–0.25 mm copper. The MCU USB supply group reaches C_USB over 6.665 mm, including 2.465 mm at 0.16 mm. C_TEMP reaches the existing ground via over 1.993 mm of 0.20–0.25 mm copper. At that checkpoint the 3.3 V rail had 22 physical islands and ground had seven. The USB bypass impedance and motor shunt return performance still need qualification. [Measured branches and before/after connectivity](routing-checks.json).

At the preceding checkpoint the 3.3 V regulator also fed the buzzer clamp cathode and the phase-A current amplifier supply pin. DATA_VBUS joins the data connector and ESD bypass to the data-input diode and voltage-sense divider. The status LED supply pin remains open. These three joins use 0.25 mm copper and six additional 0.45/0.30 mm vias. The DATA_VBUS path measures 46.907 mm across three layers. Its operating voltage drop under load remains unverified. Gerber readback retains the existing USB and flash reference coverage, with zero additional ground void on the checked critical trace projections. The 37 closed-case connector-motion checks pass.

The buck regulator output at the preceding checkpoint reached the bottom 3.3 V test point, all three driver microstep inputs, the driver reset pull-up network, the buzzer supply and the DNP encoder supply lands. A 9.508 mm × 0.250 mm inner1 trace connects two plated barrels. The test-point branch uses 1.072 mm of top and 5.371 mm of bottom copper and one new tented 0.45/0.30 mm via. This reduces the rail from 28 to 26 separate terminal groups. The driver logic supply pin, flash supply and several MCU supply pins still need connections. Refilled KiCad reports 60 open items across the board. The new plane clearances preserve the projected copper beneath the existing USB, flash, crystal, sense and switching paths checked in the routing measurements. The largest ground region measures 821.830 mm². Switching current, return impedance and thermal behavior still require qualification.

The second buck-output capacitor and the buzzer transistor source now have separate ground-plane returns. Their top copper measures 0.798 mm long by 0.450 mm wide and 0.446 mm long by 0.300 mm wide, respectively. Both vias are outside the solder lands. The affected phase A analog and USB configuration-channel traces retain their connections. Refilled KiCad results improved from 64 to 62 unconnected items and ground now has eight islands. The regulator-output capacitor, both shunt returns and the remaining ground islands need further routing.

Both A4988 ground pins connect to the exposed pad on 0.400 mm top traces. ROSC and the driver logic bypass share this ground. A 2.744 mm long, 0.375 mm wide top trace connects the exposed pad to the inner ground plane through a tented via outside the solder lands. Copper plots also confirm the IOVDD33 bypass and phase B current amplifier reference-to-supply strap. These joins reduce ground from 15 islands to 10 and V3V3 from 30 to 28. Both shunts still need their own 0.600 mm power returns. The thermal path and production stack remain open. The regulator-output capacitor ground is still open because the screened direct route overlaps the ADC bypass ground land.

Both J_DATA supply contacts now reach C_ESD and U_ESD. The second USB ground contact reaches its plated shell anchor on a 0.450 mm top trace. The MCU TESTEN strap reaches its exposed ground pad, and its I/O bypass capacitor C_IO10 has a 1.613 mm top return to a new 0.45 mm pad / 0.30 mm drill ground via. Fresh Gerber readback covers the full footprint of all four added traces. These four joins reduced the refilled KiCad unconnected-item count from 75 to 71. DATA_VBUS still has three groups: the USB connector/protector/capacitor, the supply diode/sense resistor, and the status LED common. The two power-receptacle contacts are a separate net.

The 100 nF C_ESD is now on top at (14.56, 6.66) mm next to U_ESD. C_USB remains the separate MCU capacitor. On the previous board C_ESD's supply land was isolated and the demonstrated ground path was 23.744 mm. The revised Gerbers show a 4.651 mm planar supply path, including 2.842 mm on the bottom and two full-board barrel traversals. Ground connects directly on top in 1.194 mm. For a nominal 1.6 mm board, supply barrel travel adds approximately 3.2 mm. The local branch keeps the buzzer connected, with its bottom trace 4.28 mm longer. J_DATA.GND1 reaches the existing plated EH3 shell anchor. Both USB reference projections and the flash reference outside its via transitions are preserved. These measurements do not establish ESD performance. [Plotted loop check](check-usb-bypass.py) · [ST USBLC6-2 layout guidance, page 6](https://www.st.com/resource/en/datasheet/usblc6-2.pdf#page=6)

The existing D+/D− feed-through under U_ESD is 2.298 mm long with 0.20 mm traces and a 1.70 mm edge gap. On OSH Park's FR408HR four-layer prototype stack, the published 90 Ω row is 0.2286 mm wide with 0.127 mm edge gap and a 91.5 Ω prediction. This board requires at least 0.15 mm spacing. A 2-D screen of an isolated uniform section on that reference stack gave 136.7–139.0 Ω for the present spacing and 90.9–94.5 Ω for 0.285/0.160 mm width/gap on two mesh sizes. These are uniform-line estimates, excluding the U_ESD package and transitions. A 0.730 mm wide constant pair corridor reaches the connector neighborhood, but neither side of U_ESD reaches the series resistor neighborhood with a 1.5 mm fanout allowance on the present top copper and ground projection. Full D+/D− closure, the production stack and coupon remain open. This reference service lists a 0.1016 mm minimum annular ring and no filled/plated via-in-pad service. [Stack and impedance table](https://docs.oshpark.com/services/four-layer/)

The power receptacle VBUS2 pad, TVS, bulk capacitor, PD controller and both motor-driver supply pins now share a verified copper connection. The new 15.394 mm inner2 feed measures 0.450 mm wide in the plotted artwork. A 17.252 mm temperature-data trace moved to inner1 and measures 0.160 mm wide. The enable signal remains connected after a 0.060 mm detour. The nearest new ground opening is 1.086 mm from projected USB, flash, clock or switch copper, and the inlet-feed checkpoint retained 827.380 mm² of contiguous inner1 ground. The new 0.45 mm pad / 0.30 mm drill via at the TVS has a drill-to-top-mask gap of 0.157 mm and a drill-to-top-paste gap of 0.375 mm. VBUS1 and R_PD.pin1 are still separate. Both receptacle contacts and the rest of the board require completion before power testing.

The power receptacle VBUS2 pad and D_TVS.pin2 now share 5.650 mm of top copper. The composed artwork measures 0.450 mm between pad centers. The new trace is fully masked outside its two intended endpoint openings. Its edge clears every other top mask opening by at least 0.153 mm. 

Both A4988 VBB pins, the motor bypass, the charge-pump reservoir, the bulk capacitor, the input diode anode and the PD controller VBUS pin now share a copper connection. The new 7.581 mm inner2 route uses 0.45 mm copper. A separate 5.874 mm data-port power route crosses on inner1. The plotted neck measures 0.450 mm on each layer. The change uses existing vias and leaves 835.528 mm² of contiguous inner1 ground. The new ground opening stays at least 3.504 mm from the projected USB, flash, clock and buck switch copper. Power drop, transient response and thermal behavior remain unqualified.

The local motor-supply bypass capacitor C_VM now reaches both A4988 VBB pins and the charge-pump reservoir. A 0.45 mm bottom branch reaches the existing motor-supply copper through a 0.45 mm pad / 0.30 mm drill via. The drill edge is 0.229 mm from the closest top mask opening and 0.335 mm from the closest top paste aperture. C_ESD moved 0.20 mm in +X and 0.30 mm in +Y and retains its ground connection. Transient behavior, loop impedance and thermal performance require verification.

The A4988 VBB1 and VBB2 motor-supply pins now share a physical connection with C_VCP. A 1.426 mm bottom branch and one 0.45 mm pad / 0.30 mm drill via join VBB2. The nearby SENSE2 inner2 segment length increased by 0.018 mm. Gerber readback measures 0.450 mm copper between the VBB vias and 0.450 mm along the SENSE2 segment. The new drill edge clears the nearest top mask and paste openings by 0.248 mm. The motor loop and current-sense accuracy remain unqualified.

The motor-supply side of C_VCP now connects to A4988 VBB1 through two 0.45 mm pad / 0.30 mm drill vias and a 0.45 mm bottom trace. The red-status via shifted 0.125 mm and its signal remains connected. The plotted bottom copper measures 0.450 mm wide between via centers. The VBB1 drill edge is 0.157 mm from the closest top mask opening and paste aperture. This branch has no measured load or transient performance.

The A4988 charge-pump pins CP1, CP2 and VCP now connect directly to their capacitor lands on top. The two 100 nF ceramic capacitors rotated 180° at their existing centers. The top placement file records both rotations. Gerber readback measures minimum copper necks of 0.240, 0.240 and 0.280 mm respectively. All prior terminal groups are retained. The two driver shunt-to-ground returns still require routing.

The buck switch pin and bootstrap capacitor now reach the inductor on top copper. The new 2.183 mm route includes a 0.412 mm section at 0.26 mm width and a 1.452 mm section at 0.45 mm width. Gerber readback measures a 0.260 mm minimum neck from SW to the inductor. The buck ground copper and its via retain their previous geometry. The displaced blue-status signal is connected through one new via. Power loss, switch-node waveform and EMI still need verification.

The motor-voltage divider, filter capacitor and RP2040 GPIO28 are connected. The new 24.686 mm branch uses two 0.45 mm pad / 0.30 mm drill vias and 16.720 mm of inner1. At that step the contiguous ground polygon measured 841.558 mm² and passes the 700 mm² project minimum. The new clearance opening is 0.903 mm from the nearest projected USB, flash or clock trace. The temperature-sensor clock remains connected. Analog accuracy and noise still need hardware verification.

The DVDD50 pin now reaches its 1.1 V bypass capacitor on top. Gerber readback measures a minimum copper neck of 0.180 mm. Five distinct 1.1 V groups remain, including the regulator output.

The RP2040 GPIO2 output now reaches the green status transistor and its pulldown through 0.16 mm top and inner2 copper. Two 0.45 mm pad / 0.30 mm drill vias make the transitions. The adjacent blue status signal retains every terminal after a local detour.

Seven further 0.30 mm supply branches reduce the rail from 37 terminal groups to 30. Their planar lengths range from 1.88 to 7.623 mm. Short top connections on C_IO1 and C_XOUT reach the existing ground plane with 0.30 mm drills. Ground now has 18 terminal groups, down from 20. The two shunt-to-driver ground returns remain open. These additions preserve the measured flash and USB reference coverage.

Six earlier 0.30 mm top traces merge six previously separate 3.3 V supply groups, taking the rail from 43 groups to 37. Native geometry and Gerber readback agree, and KiCad reports six fewer unconnected items after refill. These joins use no new vias. The full rail still needs routing and voltage-drop verification.

The RP2040 QSPI_SD2 connection to flash now measures 15.210 mm on top and inner2. The previous chip-select and buzzer terminal groups remain connected after relocating their copper. Gerber readback shows full-width inner1 ground along SD2 outside a 0.50 mm radius around each of its two through vias. Inside those two regions, 1.482 mm of trace centerline projects beyond the ground copper. QSPI_SD0 remains open, and bus timing and return behavior at the vias still require verification.

The SWDIO connection now reaches its bare underside probe from the RP2040 across top, inner2 and bottom copper. Three 0.45 mm pad / 0.30 mm drill vias carry the 0.16 mm trace. Gerber readback preserved every previously joined terminal group.

Three 0.30 mm supply traces join both buck output capacitors, the optional encoder supply lands, and the VREG input capacitor to the existing MCU supply island. This reduces the number of disconnected 3.3 V terminal groups from 46 to 43. The supply still needs distribution to the remaining groups.

The A4988 SENSE1 pin now connects to its current-sense resistor on top. Moving one ground via made room for the trace. The motor supply capacitor retains a 0.45 mm ground escape, with a new 0.60 mm pad and 0.30 mm drill. A comparison of physical terminal groups found every previous connection intact. Both shunt-to-driver ground returns still require routing.

Earlier routing connected BOOT_PAD, BUCK_BST, LED_R, MCU_DP, PD_GOOD, QSPI_SS, RUN, SWCLK, TEMP_SCL and TEMP_SDA. All previous terminal connections are retained. The largest connected ground group grew from 59 to 69 terminals. Both power-port CC nets are connected. Every one of the 17 routed USB segments has full-width adjacent ground in the Gerber readback. The remaining USB data connections, differential impedance and flash timing still need validation.

On the top layer, the measured copper width from the buck BST pin to its capacitor is 0.300 mm. Power distribution, motor outputs and the dedicated driver ground returns also need work. Moving C_BUCK_IN by 0.125 mm in +X and moving C_BUCK_OUT1 and Q_STATUS_B by 0.050 mm in +X freed a second current-sense escape. U_DRV.SENSE2 now reaches R_SB.pin1 through 0.32 mm top traces and a 1.341 mm long, 0.45 mm wide inner2 connection. Two through vias use 0.45 mm pads and 0.30 mm drills. The ground probe and both displaced status signals remain connected. The plotted copper retains all previously joined terminal groups. Current-sense loop performance and the two ground returns still need verification. The separate phase-B power trial has 43 connected nets and passes 46 of the 59 placement targets. It uses different component positions.

[Routing checks and remaining opens](routing-checks.json)

## Enclosure and population

The model keeps the 35 mm case, two same-edge USB receptacles, side-entry motor harness, four fasteners and two PCB holes. All 4,560 pairs of fitted supplier model envelopes were screened. Their smallest nominal separation is 0.450 mm between C_BUCK_IN and C_ESD. No fitted envelope intersects the lid, tray or fastening hardware. The temperature sensor clears the lid by 5.239 mm. All 37 connector and tool sweeps clear their modeled obstacles. The 12.7 mm and 13.0 mm USB bodies seat together with 1.95 mm between them. Both crown LED sightlines are clear. The power LED also has a clear side sightline.

The actual kit plugs, removal tooling and rear motor fastening interface still need bench verification. The motor supplier verifies shaft-face threads only. Bare copper, drill, mask and paste exports are for engineering review. Release remains blocked by open connections, the critical power/return geometry and stackup/process qualification.

[Component clearances](fitted-clearances.json) · [Connector motion](connector-motion.json) · [LED sightlines](led-sightlines.json)

## Reproduce

From the study directory, with its pinned dependencies installed, run the following. Use a new directory for the Gerber export. The full electrical release check returns a failure until the remaining electrical paths are routed.

~~~sh
trial=experiments/compact-locality-routing
bun "$trial/build.ts" /tmp/nema-locality.json
python scripts/measure-locality.py /tmp/nema-locality.json /tmp/nema-locality-distances.json
python scripts/inspect-copper.py /tmp/nema-locality.json /tmp/nema-locality-native.json --development-clearance
python mechanical/compact/check-single-sided.py /tmp/nema-locality.json --positions "$trial/top-placements.csv"
python mechanical/compact/check-cam-export.py /tmp/nema-locality-plots --board /tmp/nema-locality.json --report-only --require-clean-silkscreen --measure-single-sided-power
python scripts/check-critical-paths.py /tmp/nema-locality.json /tmp/nema-locality-critical.json --routed
~~~

Export the same native board using the pinned Circuit JSON to KiCad converter and run KiCad DRC with zone refill. Pass its JSON output as the penultimate argument below.

~~~sh
python "$trial/review.py" /tmp/nema-locality.json /tmp/nema-locality-native.json /tmp/nema-locality-plots/cam-readback.json /tmp/nema-locality-distances.json /tmp/nema-locality-drc.json /tmp/nema-locality-review.json
~~~

For independent USB bypass readback, install scikit-image with the CAM requirements and run `python "$trial/check-usb-bypass.py" /tmp/nema-locality.json /tmp/nema-locality-plots /tmp/nema-usb-bypass.json`. The hosted snapshot also checks both named capacitor-terminal groups on freshly built native copper.
