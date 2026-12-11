# NEMA14 JST coordinated critical routing study

The accepted board remains at **55 of 70 physically joined nets**. The phase-B trial connects the driver to the positive shunt pad and takes a separate sense pickup from that pad. Four previously joined terminal groups split elsewhere. The trial is rejected for integration and fabrication. Its connector placement, enclosure, motor pin mapping and fitted component positions match the control.

[Accepted PCB, top/bottom artwork and 3D assembly](../phase-a-winding/README.md) · [Measured results for every trial](results.json) · [Pinned autorouter inputs and logs](router-replay.zip) · [Escape studies and independent plots](copper-and-clearance.zip) · [Phase-B trials, drill files and copper checks](phase-b-power-trial.zip)

| Geometry checked | Nets joined, native and Gerber / 70 | Refilled KiCad unconnected items | Native shorts / clearance errors | Gerber shorted groups / named clearance errors |
| --- | ---: | ---: | ---: | ---: |
| Accepted control | 55 | 33 | 0 / 0 | 0 / 0 |
| First coordinated seed | 53 | 35 | 0 / 0 | 0 / 0 |
| Separate positive pickups, original ground test point | 52 | 37 | 0 / 11 | 0 / 3 |
| Relocated ground test point, original stub width restored | 52 | 37 | 0 / 0 | 0 / 0 |
| Driver and positive sense connected, both power feeds interrupted | 51 | 38 | 0 / 0 | 0 / 0 |
| Driver and positive sense connected, both power feeds restored | 52 | 36 | 0 / 0 | 0 / 0 |

### What the autorouter did

Both Capacity Autorouter 0.0.1169 requests included the actual ESD-to-resistor USB differential section, connector D+ branch, outstanding motor outputs, phase-B positive sense pickup, RP2040 1.1 V island and the connections displaced by the trial. All four layers of through barrels were represented and the ground-reference layer was reserved. Motor copper was requested at 0.45 mm. USB used 0.170 mm traces and a 0.180 mm pair gap as a geometry screen. Fabricator stack and 90 Ω impedance qualification remain open.

| Input | Requested joins | Owned fixed paths | Wall time | Peak observed process RSS | First failed path |
| --- | ---: | ---: | ---: | ---: | --- |
| First | 10 | 422 | 3.03 s | 482,108 KiB | Phase-B driver and positive pickup |
| Separate shunt launches and explicit temperature-data restoration | 12 | 421 | 3.26 s | 489,704 KiB | Temperature-sensor pull-up and underside encoder SDA |

Both attempts ended in the port-point solver before producing a completed route file. The archived inputs, errors, timing and checksums preserve that outcome. To replay either one, extract the router archive, run `npm ci` at its root and run `bun trace-checkpoint-dec8.ts first/input.srj.json router 90 2` or substitute `separated-pickups/input.srj.json`. Each original process also had a 100 s outer watchdog and a 1,700,000 KiB RSS ceiling. The boards in the electrical archives were built by applying the separately evaluated manual candidates.

### What the copper checks establish

- The fixed ground test point and its 0.35 mm bottom trace obstruct the useful phase-B driver escape. A narrow experimental path fails when restored to the required width. Moving the bare test point from (−3.00, −9.55) to (−3.40, −7.65) mm cleared the launch while preserving the 0.35 mm stub. This was the smallest passing move on the sampled 0.10 mm grid. It would require a matching test-fixture change.
- Of 2,500 shunt poses sampled around the existing negative power and sense contacts, only the original pose retained the screened electrical contacts, courtyard and locality requirements together. Reopening the neighboring temperature-data traces allowed two separate through-via exits from the original positive shunt pad.
- In the rebuilt trial, a 0.45 mm, 8.856 mm inner-layer segment joins the driver and shunt launches. The separate 0.20 mm sense path adds 4.474 mm and a through via beyond the shunt launch. Removing the actual positive pad disconnects the amplifier from the winding. The independent pad-cut check passes for both phase-A pickups and the phase-B positive pickup.
- Reopening two inner2 power traces allowed the winding to pass. Reconnecting LOGIC_IN first took 8.261 mm. PD_VBUS then took 21.220 mm across inner2 and bottom using existing barrels. Those replacements restore the previous power terminal groups. PD_VBUS already had other open terminals on the control.
- The remaining local obstruction is at **U_IB.IN_NEG**. The closest top-side approach is separated by 0.706 mm of excluded centerline space containing the adjacent IN_POS pad, its new escape trace and its new via. The layer-region search included positive-area intersections with legal through-via space, 0.20 mm sense width and the reserved inner1 plane. It found no return from the existing negative pickup to IN_NEG with that positive launch fixed. This result applies to the measured geometry and retained constraints. The smallest identified area to reopen is the pair of **INA240 input escapes together**, with the negative shunt pickup and its terminal continuity treated as required. A different positive launch or amplifier pose still needs a coupled witness. Moving the ground test point alone cannot solve this.
- The final trial completes B_DRV_PLUS but splits B_PLUS, TEMP_SDA, VM_SENSE and LED_G. All four must be recovered before comparison with the control. USB D+/D− and MCU 1.1 V are also open. KiCad reports seven dangling vias and 116 library notices in addition to 36 unconnected items. All 227 native vias match the drill plot, use 0.30 mm holes and have at least 0.45 mm lands. All four copper plots have complete nominal rings. This board has zero native shorts and clearance errors, zero Gerber shorted terminal groups and zero named-region clearance errors.
- Native source components, source traces, source ports and source nets compare equal to the accepted control in all five trials. Only the ground test point changes component placement in the last three trials. The accepted board retains the WAGO electrical parity review, 96 fitted top-side components, bottom DNP encoder, seven bare test points and 356 top / zero bottom paste apertures. The established enclosure and closed-lid checks are documented with the control. Rear motor mounting, lead travel and manufacturing-process tolerances still require physical verification.

The trial board with the restored feeds is SHA-256 `958c399d8e45b7b4c3f52354c8f8e5c1249f4cc2345269b7ca6b6f557eff4cc1`. The accepted board is `a2b37362f5d70d4ae0f8caca27429d0dc35e99de48cf5ee8061a42b8e670a5c3`. Each archive includes checksums for its members. The PCB build, public package and enclosure use the existing control.
