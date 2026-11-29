# NEMA14 JST USB comparison evidence

Placement only; rejected. See `docs/usb-edge-datum.md` relative to the study root. `audit.json` lists exact copper pairs/nets, per-land and slot clearances, manufacturer/CAD datums, unchanged physical records and 70 disconnected nets. `solids.json` lists SHA-verified STEP intersections, all four screw reserves and assumed insertion envelopes. `native-cli.log` records actual exit-1 build errors; `test-replay.log` records the successful regression which requires that rejection.

The native Circuit JSON files are losslessly gzip-compressed. `manifest.json` contains their compressed and original SHA-256 values. To expand one without replacing another artifact:

```sh
gzip -dc artifacts/iteration-15/datum.circuit.json.gz > /tmp/nema14-jst-usb-datum.json
```

The audit, figures and test readers accept the compressed form directly. Fresh `render.ts` outputs plain JSON at the default location, or a temporary directory selected by `NEMA14_USB_ARTIFACTS`. The new regression regenerates all controls in a temporary directory and compares original source/physical records, then runs the pinned native CLI. It does not use a golden pass to hide present failures. No routed candidate is present. No DRC check, board rule or accepted design file was disabled or edited.

The review PNG/SVG is an original, labelled convex-body projection of native OBJ transforms; exact STEP intersections are recorded separately. The native top/bottom SVGs show the PCB placement, including its failures. No selected USB plug or applicable enclosure CAD was available; generic envelope clearance is not actual fit.
