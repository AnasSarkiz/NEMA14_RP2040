# NEMA14 JST bottom probe CAM and square mark

Full102-component side-entry comparison from415f55c/7a053df. Accepted controller, main, both original boards and NEMA14 WAGO remain unchanged. Review `experiments/bottom-brand/index.circuit.tsx` using its package's default native `tsci build --routing-disabled --disable-parts-engine`. It discovers one circuit; exit1 retains the two inherited USB body-bounds errors. This is not a clean routed or fabrication-ready board.

## Seven bare probe lands

Exactly seven dedicated1.1mm lands remain bottom with their seven native role labels, declared nets, mask openings, XY and courtyards unchanged. They remain isolated from their intended upstream copper in this deliverable. Native records preserve all36 existing traces and20 original0.30mm-hole/0.55mm-pad vias. Physical copper remains0shorts,1inherited spacing pair,61disconnected nets;302native port-open errors, VREG length and inherited pad/pad clearance remain. Full side-entry locality47/59; separate accepted-controller gate25/59.

Pinned Core0.0.2110 circle SMT API has no explicit no-paste boolean. `coveredWithSolderMask` would also remove the exposed probe opening and is unsuitable. A scoped recursive clone applies `solderPasteMargin=-radius` only to the seven named circular testpoint footprint pads. Core clamps the resulting paste radius to zero and emits no paste record. Other footprints never enter that function. `BeforeProbePasteControl` is a non-default diagnostic control.

Fresh before/after renders use separate Bun processes, avoiding runtime component-instance counters in warning strings. The before render reproduces frozen7a physical/paste data (only previously documented asset transport and at-most4ULP redundant trace-length semantics apply). All non-paste records in the same-runner before/after pair are exactly equal.

| Actual native / Gerber result | Before | After |
| --- | ---: | ---: |
| Total native paste records |319|312|
| Bottom paste records / actual plot objects |15|8|
| Bare probe paste flashes |7×0.77mm|0|
| Probe copper circles / open mask circles |7×1.1mm|7×1.1mm|
| Unrelated bottom apertures (USB retention slots) |8|8, exact native records and plot shapes|

Pinned Gerber exporter0.0.112 still identifies itself as0.0.111 in its header; no dependency bump. Gerbonara1.6.3 independently reads the actual RS-274X copper, mask and paste. Removing one globally allocated paste aperture renumbers subsequent D-codes, including unused definitions in other files. Canonical comparison resolves each aperture to its exact definition, retaining every coordinate, size, transform and polarity; only declared creation timestamps are ignored. Every other Gerber/drill graphic is unchanged. Reader LR0/180 warnings on pre-existing macros are retained and bounded: target circles are rotation-invariant, retained centrally symmetric pills are unchanged, and exact canonical command comparison preserves transforms independently of that reader limitation. This is scoped preservation, not general CAM DRC or stencil-process qualification.

## Official square mark

Source is the official Desktop `branding/icon.svg`, SHA256 `86a65e0e35b1b2046b2ed29516a4768f53fac6dac4af8133085615828d746a90`, downloaded from `https://raw.githubusercontent.com/tscircuit/tscircuit-desktop/main/branding/icon.svg`. Its original rounded square, two source-derived glyph shapes and pin1dot are retained as a single-color positive ink field with three negative cutouts. No typed substitute, expanded thermal glyphs, bitmap or `SilkscreenGraphic` duplicate representation is used.

The4.2mm badge is centered at(-4.7,11.5)mm above the existing wordmark.23native bottom `silkscreenpath` strokes,0.15mm width, make both viewer and actual Gerber ink. Connected hatch/contour strokes are walked without adding ink across cutouts. Numerical curve flattening and hatching produce0.0401% area difference from source-scaled shape. X coordinates are mirrored for normal underside reading; the dot is upper-left in that view.

Measured nominal ink gaps: bottom copper1.475113mm; all drill openings0.349919mm; prior bottom silk0.415701mm; bottom courtyards/encoder5.515072mm; physical screw circles3.004734mm; conservative screw squares3.000000mm; board edge3.900000mm. Copper, component poses, prior silk, four screw reserves,35mm outline, sideways JST, opposite USB poses/shell-only overhang and bottom encoder are unchanged.

Independent actual bottom Gerber readback finds all3570nonzero native logo segments, exactly three major cutouts and no tiny pinholes. Cutout areas are0.748600,0.583556 and0.132290mm². Minimum ink web between cutouts is0.185718mm. Exporter coordinates quantize by at most0.000001mm; actual Gerber/native ink symmetric-difference fraction is3.112e-7. Every non-bottom-silk Gerber/drill graphic is unchanged from the paste-suppressed control. Direct comparison to the official SVG also records native round-stroke corner rounding (maximum deviation about0.0311mm, bounded by the0.075mm stroke radius); this is not an exact polygon import or the thermal artwork's expanded glyphs. No viewer/CAM omission is observed; this does not qualify silk printing tolerances.

## Native viewer and limits

`review/nema14-jst-bottom-brand-partial.png` is a fresh actual pinned CLI 3D-tab screenshot (viewer0.0.652), not a CAD renderer or synthetic image. Models loaded; bottom orientation, all seven lands, encoder footprint, square glyphs/dot and wordmark were visually inspected. Exact native input SHA256: `ba52f4593c3616d5285d3edabc22babdbd4cd87619f4cfd5fd1cbd5c23e106d4`. Only SHA-pinned supplier OBJ URL transport is embedded for the viewer; all other native records match. Early heavy stroke representations crashed the viewer; the final23-path representation successfully loaded and was captured. External telemetry/font/style request errors are archived separately.

The seven TP approach courtyards still have nominal minimum screw gap0.059086mm and copper edge margin0.250000mm. Motor rear-face, shaft/magnet, spacers, exact screw hardware, enclosure and probe-fixture envelopes are unavailable; mounted probe access remains unverified. One inherited C_REF gap0.085000972mm<0.15mm, two inherited original-hole star tolerance failures, VREG whole-loop decision, unfinished routing, manufacturing and fit gates remain. All CAM is marked DO-NOT-FABRICATE. No merge, supplier contact, process adoption or order.


## Corrected drill screen

The f54c242 first badge at(-4.7,11.5)mm is a rejected control: it crossed the left Power USB locating NPTH (`pcb_hole_5`) by0.282735mm² despite clearing copper. Only the badge moves1.2mm in+X to(-4.7,11.5); Cu, mask, paste, components and other silk are untouched. The corrected generator and independent native audit require at least0.25mm ink-to-every-drill opening, including nonplated USB pegs, plated slots and vias. Measured minimum is0.3499186mm; no drilled outline is clipped or waived. The original image/source/report remain archived under `rejected-peg-overlap` and the old commit, not presented as accepted fit. The fresh native-viewer image replaces that rejected view.


## Corrected drill screen

The first badge at(-5.9,11.5)mm crossed USB locating NPTH `pcb_hole_5` by0.282735mm² of ink despite clearing copper. That control is rejected and preserved at `artifacts/iteration-21/rejected-peg-overlap`, including the real native board and first viewer image. The badge alone moved+1.2mm inX to(-4.7,11.5); every existing copper record, component pose and prior silk record is unchanged. The final screen checks all actual NPTH, plated slots and via drill openings, in addition to exposed copper, screw reserves, encoder/courtyards, existing ink and board edge. A regression requires the real rejected control to fail and the corrected badge to have at least0.25mm nominal drill/silk clearance. Actual minimum is0.349919mm; no hole/process/rule is changed.

The corrected full native API/defaultCLI, independent Cu/geometry and actual CAM readback pass this scoped regression locally. NativeCLI retains its genuine exit1for2inheritedUSBbounds; partialboard0short/1inheritedspacing/61opens unchanged. Fresh actual native3Dviewer capture uses nativeJSON SHA256 `4425be92b0bf5d7da8c258e70da5a6eadaf9aa29d90aaaebf1a79ffbcce8e7d9`, PNG SHA256 `6d6a999b1fe3761739b50f565d59ed8f166b2c1b93a39bfdb9c297520a428ec6`. This image supersedes the first badge image.

Exact f54c242 hosted run46445204945/job141940681363 passed all regressions, source, electrical and placement; only unchanged25/59locality failed. That run did not include the new independent drill/silk gate and does not qualify the rejected badge position. Corrected-head hosted status must be checked separately.
