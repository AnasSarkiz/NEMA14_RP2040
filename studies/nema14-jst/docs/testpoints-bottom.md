# NEMA14 JST: all dedicated test points on bottom

The deliverable is a **complete 102-component side-entry variant of 415f55c**, with all seven dedicated test lands on bottom. It does not use the rejected compact full-population comparison. The e68613b and be22537 evidence, controls and candidates are preserved. Main, the accepted controller, original boards and NEMA14 WAGO are unchanged.

Open `experiments/testpoints-bottom/index.circuit.tsx` in tscircuit. It exports the full `candidate.tsx`. From that directory, the pinned native CLI `tsci build --routing-disabled --disable-parts-engine` discovers **one** circuit. The explicit-file native entry is also tested. A no-file successful build is not counted as validation.

## Every dedicated land

Independent enumeration finds exactly seven `<testpoint>` declarations in the source TSX and seven `simple_test_point` records in produced Circuit JSON. Every 1.1 mm circular exposed land and its native port/courtyard are bottom; no test-land copper remains on top. XY, diameter, roles, source ports and logical nets are unchanged. The original custom test-point footprints had no associated top-side reference text; readable bottom vector markings were added at 0.15 mm stroke width, without modifying other markings.

| Reference | Declared net | Retained XY, mm | Bottom marking | Physical upstream connection |
| --- | --- | --- | --- | --- |
| TP_3V3 | V3V3 | 10.363, -7.833 | 3V3 | open |
| TP_GND | GND | 16.608, 10.601 | GND | open |
| TP_SWCLK | SWCLK | 16.1, 1.07 | CLK | open |
| TP_SWDIO | SWDIO | -15.35, -16.7 | DIO | open |
| TP_RUN | RUN | 16.525, -15.325 | RUN | open |
| TP_BOOT | BOOT_PAD | -12.517, -8.808 | BOOT | open |
| TP_BOOT_GND | GND | -9.071, -15.359 | BGND | open |

**Declared nets do not prove copper connectivity.** All seven lands were isolated islands in the starting partial routing and remain isolated; no existing routed connection was severed. No transition via is required to preserve a pre-existing connection, and no disconnected via is presented as a reconnection. The unclosed test-point connections are:

- TP_SWCLK → U_MCU.SWCLK.
- TP_SWDIO → U_MCU.SWDIO.
- TP_RUN → U_MCU.RUN and R_RUN.pin2.
- TP_BOOT / BOOT_PAD → R_BOOT.pin2.
- TP_3V3 → the existing split V3V3 rail, including MCU/supply pins.
- TP_GND and TP_BOOT_GND → the existing split GND network.

The exact other islands for each point are in `artifacts/iteration-19/summary.json`; the complete 61-net island list is `existing-open-nets.json`. Test points are positioned and assigned, but are **not yet functional board-wide probe nodes** until upstream routing is completed.

## Actual full-board copper and native results

| Check | Starting full side-entry control | Bottom test-point full variant |
| --- | ---: | ---: |
| Actual retained traces / original-hole vias | 36 / 20 | 36 / 20 |
| Copper shorts | 0 | 0 |
| Spacing findings | 1 | 1, same inherited pair |
| Disconnected nets | 61 | 61, same islands |
| Copper edge / drill spacing / screw copper / hole-trace findings | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Component/courtyard conflicts introduced | — | 0 |
| Test lands bottom / top | 0 / 7 | 7 / 0 |

Every complete native trace and via record is unchanged against a freshly generated full control. Every unrelated component, CAD transform, land, plated slot, hole and physical net remains exact. The 35 × 35 mm outline, four physical screw reserves, sideways JST, opposite sideways USB poses and 0.890000 mm shell-only overhang, bottom DNP encoder footprint and top DNP capacitors remain. All 59 locality distances are unchanged: the side-entry comparison remains 47/59; the separate accepted-controller gate remains 25/59. Four Kelvin pickups and both 0.60 mm barrel-inclusive returns are preserved by exact copper identity; no fabrication process is changed.

The inherited spacing is C_REF.pin2 (GND) to B_DRV_PLUS via at **0.085000972 mm**, against unchanged 0.15 mm. Native API checks report **302 port-not-connected errors, one VREG too-long error and one `pcb_pad_pad_clearance_error`** for that physical pair. Placement retains the two USB component-bounds errors; copper/drill edge guards stay enabled. Both explicit-file and default native CLI builds exit **1**, and independent audits of their actual copper reproduce 0 shorts / 1 spacing / 61 open nets. The retained 1 mm VREG limit, two original-hole star tolerance failures and unfinished routing remain blockers; see the preserved coupled-decision report. This is a verified layer change on a partial routed board, not a clean or fabrication-ready board.

## Underside access and geometry

All seven retained 1.4 mm land courtyards are clear of each other, the bottom encoder footprint and all four 3.2 mm-radius screw reserves. The tightest courtyard-to-reserve gap is **0.059086 mm at TP_RUN**, unchanged in XY from the starting layout. This is nominal geometry, not an allowance for an unspecified probe barrel. All lands retain their original 1.1 mm exposed metal. Minimum copper-to-board-edge distance is 0.250000 mm at TP_SWDIO, exactly the retained nominal board rule; process-adjusted edge margin is not qualified. Minimum new marking-to-bottom-copper gap is 0.498325 mm. New marking strokes clear actual bottom copper by at least 0.15 mm, stay at least 0.25 mm inside the outline, and avoid encoder and screw reserves.

All 92 populated supplier body transforms are unchanged from the independently checked full control. The additional native OBJ screen checks their actual triangles at or below the −0.8 mm PCB bottom surface; the supplied models have no body portions there. It does not infer unavailable solder-tail, motor or mounting hardware geometry. A separate mechanical-only native coupon renders the actual optional AS5600 supplier model on bottom without changing the full board's DNP setting. Its native transformed model spans XY about ±2.45 × ±3.00 mm and Z −2.50 to −0.80 mm. The nearest retained test-point approach courtyard is **8.609838 mm** from that model's convex projection.

**Mounted motor/probe access is not verified:** exact motor rear-face, shaft, magnet, spacer/standoff, screw hardware, enclosure and probe/fixture dimensions are not supplied. The data establishes nominal bare-board land access and component/encoder clearance. It cannot guarantee probing while mounted to the motor. No generic motor envelope or probe size is silently treated as the selected hardware.

## Actual native 3D snapshot

![NEMA14 JST](../review/nema14-jst-bottom-testpoints-partial.png)

The image is an actual screenshot of the pinned tscircuit CLI's **3D tab, viewer 0.0.652**, using this exact tested complete-board Circuit JSON. The bottom face, seven lands/markings, four mounting holes and DNP encoder footprint were visually checked. Supplier OBJ bytes are SHA-pinned and embedded for loading; every native record except model URL transport is unchanged. The PNG and tested JSON hashes are in `viewer-source.json`. External telemetry/style/font-index fetch failures are retained in viewer diagnostics; the native board, copper and supplier models loaded. This screenshot is not a substitute CAD renderer or a synthetic image and does not establish full electrical or mechanical acceptance. A separate copy is saved in the user's Library; private Library identifiers are returned in chat rather than published here.

## Reproduce

```sh
# From studies/nema14-jst, using the frozen dependencies:
python experiments/testpoints-bottom/test.py
npm run typecheck
# Native user entry:
cd experiments/testpoints-bottom
tsci build --routing-disabled --disable-parts-engine
```

The regression rebuilds the full control and candidate, proves the exhaustive land/net/layer contract, checks independent copper islands and all new underside geometry, compares native API/CLI physical data, and verifies that the default entry builds exactly one full circuit. The inherited failures are expected and remain explicit. No router, gate suppression, new fab process, merge, order or supplier communication is involved.
