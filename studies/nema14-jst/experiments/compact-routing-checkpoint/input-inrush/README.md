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
