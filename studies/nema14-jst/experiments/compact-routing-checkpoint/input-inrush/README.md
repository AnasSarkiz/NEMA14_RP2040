# NEMA14 JST two-port attach model

The control board still has the direct motor rail. This isolated ngspice implementation exercises the power sequencing before a switch, footprint and passive values are committed to the board. Run `ngspice -b attach.cir` in this directory.

The DATA and PD diode feeds converge upstream of a separate slew-limited logic stage. This keeps the buck's 10 µF reservoir off both raw connectors. The 47 µF and local 0.1 µF motor capacitors sit after a reverse-blocking motor stage in this model. The model requires both raw voltage over 12 V and asserted low PG before it allows forward current into that reservoir. Raw VBUS still supplies the CH224A and its 1 µF capacitor before the controller negotiates.

| Simulated case | Result |
| --- | --- |
| DATA alone | Motor 0 V, logic input 4.771 V before PD attach |
| PD at 5 V even with PG forced low | Motor 0 V |
| PD rises to 15 V with PG released | Motor 0 V |
| PD at 15 V plus asserted PG | Motor 14.993 V at 37.9 ms under the modeled 1 kΩ load |
| PD removed with DATA still connected | Reservoirs discharge with the modeled loads. Logic input is still 7.287 V at 54.9 ms from stored charge |
| Modeled reverse leakage into each source | Approximately 1 µA from the illustrative diode model |

The 20% high capacitance sweep point gives 56.52 µF motor capacitance, 12 µF logic capacitance and 1.2 µF raw PD capacitance. DATA has 0.12 µF of raw ESD bypass in this model. Add actual protection-device capacitance, converter behavior, cable/contact impedance, voltage derating, startup load and capacitor tolerances to qualify either input. The 22 and 95 mA simulation limits are charging currents under the stated test conditions. A production stage needs independent operating-current capability, transient protection, ramp tolerances, reverse-blocking verification, short-circuit SOA, fault/detach behavior and regulator startup. The model does not implement an eFuse silicon macromodel.

The fitted CH224A has a 56 kΩ request for 15 V. Its default PG output is open drain and active low. A dedicated hardware voltage qualifier and a known inactive startup state are necessary in this candidate. The existing 10 kΩ pull-up to 3.3 V and GPIO10 connection are only status indication. Isolate a valid-contract qualifier from any unpowered MCU path. Preserve the fitted 10 kΩ ENABLE_N pull-up and SLEEP pull-down for the motor bridge. [WCH CH224A datasheet](https://done.land/assets/files/ch224aq_datasheet.pdf)

The TPS25947 is a screened candidate with controlled slew and reverse blocking, rated for 2.7–23 V operating and 28 V maximum absolute input. Exact overshoot at its input with the fitted SMF18A has not been bounded. No 28 V transient qualification follows from a 15 V PD request. The TPS2660 family offers a 4.2–60 V operating range and programmable ramp, with a larger footprint and a 2 A class current limit. A switch and support circuit have not been fitted or routed. Both ports and both attach orders need measured waveforms on the actual assembly. [TI TPS25947 datasheet](https://www.ti.com/lit/ds/symlink/tps25947.pdf) · [TI TPS2660 datasheet](https://www.ti.com/lit/ds/symlink/tps2660.pdf)

## Earlier shared-switch experiment at f11e7e7

At that commit the separate candidate entry replayed the compact signal-via-escapes placement, builds the released native board, and reconnects nine existing pins before the renderer sees the circuit. Its new parts, including both eFuses, are on top. It keeps the qualified board entry and saved traces untouched. It adds 22 top-side components and replaces D_TVS. The changed branch has no routed copper. The original fitted count and the original 70/70 apply only to the control.

Run from the study root with the installed project dependencies and geometry requirements. BOARD is the frozen routed Circuit JSON and CAM_DIR is its plotted artwork.

```sh
trial=experiments/compact-routing-checkpoint/input-inrush
bun "$trial/check.ts" /tmp/nema14-inrush.json
python "$trial/check-netlist.py" BOARD /tmp/nema14-inrush.json
python "$trial/fit.py" BOARD /tmp/nema14-inrush.json
ngspice -b "$trial/enable.cir"
bun "$trial/check.ts" /tmp/nema14-inrush.json --require-fit
```

The netlist check verifies all 374 released terminals and separately checks both eFuses. D_TVS is compared by anode and cathode since its library pin numbering changed. The VM divider now senses the protected motor rail. The original 56 kΩ 15 V request, raw CH224A supply and 1 µF local bypass remain. The positive hardware qualifier requires both asserted PG and enough raw voltage. An independent open-collector buffer feeds GPIO10 and the existing 3.3 V pull-up. This reports PG assertion, including at fallback, as before. The VM enable divider separately rejects a 5 V fallback. [WCH CH224A datasheet](https://done.land/assets/files/ch224aq_datasheet.pdf)

| Function | Candidate part or value | Result to review |
| --- | --- | --- |
| Logic supply after both OR-ing diodes | TPS259470ARPWR, 6.65 kΩ ILM, 22 nF dV/dt | Screens both inputs against directly charging C_BUCK_IN. ILIM range 0.425–0.575 A under TI's table conditions. |
| Motor reservoir and both bridge supplies | TPS259470ARPWR, 3.32 kΩ ILM, 22 nF dV/dt | Screens 0.850–1.150 A. Motor current, combined source draw, fault auto-retry and SOA remain load-dependent. |
| Accepted PD and GPIO indication | MMBT3906LT1G, MMBT3904 | ngspice with gain 40 and 15 Ω open-drain sink gives 0.450 V at VM EN in fallback, below 1.183 V minimum rising threshold. At 15 V plus PG it gives 1.359 V, above 1.223 V maximum. PG release gives less than 1 µV at VM EN. |
| Input and switched motor clamps | Littelfuse SMF16A, one on each rail, band to positive | 16 V standoff, 26 V maximum at the specified 7.7 A pulse, below the eFuse's 28 V continuous absolute maximum. Thermal derating, ring overshoot, regeneration energy and final diode land/paste are open. True reverse blocking makes the motor-side clamp necessary to evaluate independently. |

TI Equation 4 gives 0.091 V/ms nominal with 22 nF. At +20% reservoir capacitance, the capacitive portion of the ramp is about 5.14 mA for the motor and 1.09 mA for logic. These values exclude operating current, late attachment to an already powered OR-ed bus, source/power-path transients and restart into load. The logic switch input adds 100 nF upstream of the ramps. At +20%, the discrete capacitors a discharged port could initially see through the conducting diode total 1.32 µF from PD (1 µF and 0.1 µF nominal) or 0.24 µF from DATA (two 0.1 µF nominal), before semiconductors, connector/cable parasitics, and dynamic load. Validate current on a dual-port live handover in particular: a running logic switch need not reapply its turn-on ramp when a 15 V source takes over from 5 V. A single shared slew limiter cannot guarantee a bounded logic ramp in that case. The attach.cir results above use ideal forward-current limits and cannot validate a running switch. [TI TPS25947](https://www.ti.com/lit/ds/symlink/tps25947.pdf) · [Littelfuse SMF series](https://www.littelfuse.com/assetdocs/tvs-diodes-smf-datasheet?assetguid=7eb8a5b6-bdd0-4561-8f19-0c3cc6f9b2af)

The trial coordinates yield 50 courtyard overlaps, 26 footprint overlaps and 15 pad-clearance errors, plus the two intentional USB overhangs. They are rejected. With every released top courtyard except the replaced clamp fixed and both screw envelopes protected, 116.142 mm² remain free in disconnected patches and narrow gaps. The proposed and replacement courtyards occupy 107.869 mm². Sampling the exact rectangular switch court at 0.10 mm centers found zero clear placements in each of two orientations (78,391 positions per orientation, touching rejected). The test near the driver found a placement conflicting with BZ1 alone, with switch courtyard centered at (−10.050, −6.729) mm. That is a possible region to reopen for one switch and does not accommodate the complete power circuit. Routing, final BOM/availability, production pads/stencil, controlled impedance and thermal checks remain open.

## Per-port handover and DATA presence

The current trial places each controlled switch before the diode OR. The 5 V DATA receptacle feeds a dedicated slew-controlled supply. The other diode now takes its input after the negotiated motor switch. The two ports therefore cannot bypass the motor switch and apply 15 V directly to the live 10 µF logic reservoir. U_PD supply, VBUS detection, R_PD and C_PD stay upstream, with the 56 kΩ request unchanged. Both VBBs, local bypass, flying-supply reference, bulk reservoir, switched clamp and VM sense follow MOTOR_VM. The controller's PG drives the raw-powered qualifier and has no dependency on the MCU's 3.3 V status pull-up.

**Behavioral tradeoff.** A POWER-only 5 V fallback keeps the PD controller alive and the MCU off until a qualified 15 V contract. DATA-only supplies the MCU independently. If POWER-only fallback must also boot the MCU, this version changes that behavior and needs a separate protected low-voltage path. A PD source change that stays above the qualification threshold while PG remains low can pass through an already-on motor switch. Arbitrary source ramps, regeneration, failed negotiations and fault retry still require actual source, buck converter, motor and cable stress tests.

Run `python experiments/compact-routing-checkpoint/input-inrush/handover.py` and `ngspice -b experiments/compact-routing-checkpoint/input-inrush/data-gate.cir`. The six handover runs exercise DATA first, POWER first and 15 V fallback/loss, at two resistive loads. The modeled DATA-only buck input settles at 4.690–4.751 V. With both ports present it reaches 14.637–14.713 V. After POWER removal the DATA-powered rail stays above 4.689 V. At a sampled 5 V fallback before first negotiation the motor rail stays below 0.001 V. Already charged motor bulk decays to 0.094–0.154 V after 235 ms under the specified loads. Internal reverse paths in the switch model are ideal. Its zero reverse current cannot qualify silicon leakage, hot Schottky leakage or live disconnect timing. Total drain after unplug depends on the load. The 5 V path also needs a minimum-source-voltage boot check at real startup current.

The candidate adds a TS3USB221ARSER high-speed bus switch after the protected USB nodes. Its OE pull-up disables both lines unless an NPN sinks OE using drive from raw DATA VBUS. This applies even when BOOTSEL ROM or application code asserts the MCU pull-up. The raw-rail bleed is 4.7 kΩ. With a 100 µA injected leakage challenge, disconnected VBUS floats to 0.415 V in the model and OE stays at 3.30 V. A continuously asserted 1.5 kΩ pull-up produces 0.015 V on the host's 15 kΩ load while isolated and 2.997 V when DATA is present. At disconnect OE crosses the guaranteed-high level about 0.597 ms after the source switch opens. This is a component model and an assumed leakage challenge. Boot ROM enumeration, writing and verifying a UF2, both cable orientations, leakage across temperature and pair impedance still need first-article evidence. [TI switch truth table and leakage](https://www.ti.com/lit/ds/symlink/ts3usb221a.pdf) · [Buck input range](https://www.diodes.com/assets/Datasheets/AP63200-AP63201-AP63203-AP63205.pdf)

The native build checks 374 original terminals, including eleven intentional rewires, with 29 new top-side components. The additional/replacement courtyards need 136.160 mm² against 116.142 mm² available with other parts fixed. That leaves at least 20.018 mm² to reclaim even before routing. Compacting the added circuitry is necessary. Existing placement reports 58 courtyard overlaps, 35 footprint overlaps and 15 pad-clearance errors plus two USB overhangs. The redesigned candidate has no copper. Its DRC, no-VIP copper/paste and USB path cannot inherit the routed control's results.
