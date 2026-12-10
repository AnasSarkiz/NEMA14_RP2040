# NEMA14 JST assembly review

This directory records the earlier two-sided placement. For the current 70-net trial use the [checked single-sided placement file](../../../experiments/compact-routing-checkpoint/trials/ground-logic-positions-review.csv).

The earlier compact board has 96 fitted placements across 44 manufacturer and supplier part combinations. There are 49 top-side and 47 bottom-side placements. The seven probe pads, optional encoder and two encoder capacitors are excluded from the fitted BOM. The [verification record](verification.json) identifies the exact compact Circuit JSON by SHA-256.

- [Fitted BOM](fitted-bom.csv) gives quantity, designators, manufacturer part number and LCSC code.
- [Placement file](placements.csv) uses millimeters from the board center and the native CAD rotation viewed in board coordinates. KiCad POS agrees on both sides for every fitted designator. Machine-specific reel rotations still need assembly review.
- The source-to-KiCad comparison matched 374 conductive lands by reference, pin number, physical center, copper side or plated-through type, and assigned net. There are 336 assigned and 38 unassigned lands. KiCad's raw POS includes 16 additional unnamed paste-only footprints. The placement export filters those entries. Copper continuity is measured separately in the [Gerber readback](../cam-readback.json).

## Bootstrap capacitor rating

The inherited circuit assigns 35 V to the 100 nF bootstrap capacitor. The specified Samsung CL05B104KO5NNNC, LCSC C1525, is rated 16 V. The capacitor connects between BST and SW. The regulator datasheet specifies an absolute limit of +6 V from BST to SW and recommends 100 nF in this position. The BOM retains the identified part and the discrepancy in the inherited 35 V field remains explicit. Physical switching waveforms and component derating remain release checks. [Exact capacitor listing](https://www.lcsc.com/product-detail/_Samsung-Electro-Mechanics-CL05B104KO5NNNC_C1525.html) · [AP63203 electrical limits and capacitor guidance, pp. 4 and 14](https://www.diodes.com/datasheet/download/AP63200-AP63201-AP63203-AP63205.pdf)

## Mask webs and paste release

The baseline Gerbers have 276 top and 118 bottom mask openings. Each numbered copper land has its own opening. The narrowest plotted mask webs measure 0.199619 mm on top and 0.199822 mm on the underside. No web fell below 0.13 mm. With a 0.00001 mm numeric tolerance, 27 top and three bottom pairs fall below 0.20 mm. Solder-mask color and outer copper weight affect the applicable manufacturing limit. [JLCPCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities/) · [Plotted mask and stencil measurements](../cam-readback.json)

The area ratio divides the aperture area by its perimeter times the foil thickness. On the existing artwork, 78 of 363 apertures fall below the 0.66 guideline on the 120 µm foil proposed for the driver coupon, 64 fall below on 100 µm foil, and all pass nominally at 80 µm. The smallest openings give a nominal foil limit of 81.59 µm. The driver coupon's proposed foil thickness still needs assembly-process qualification. [JLCPCB stencil guideline](https://jlcpcb.com/blog/stencil-aperture-design-geometry-area-ratio-tips)

The archived stencil trial uses the board and trial SHA-256 values in its verification record. It predates the R_IB relocation and the sense-resistor moves. The active board’s current mask and paste figures are in the Gerber readback above.

A separate native TSX trial insets the paste 0.005 mm from each edge on the 56 RP2040 peripheral lands, six temperature-sensor leads, and the two small leads on each of four MOSFETs. Exactly 70 of 5,128 source records change, all paste. A primitive-by-primitive comparison matched all four copper Gerbers, both masks, both silkscreens, fabrication drawing, outline and both drill plots. The nominal aperture gap is at least 0.20979 mm on each side. The flash, RP2040 and driver center-pad apertures retain the existing geometry. [Trial geometry and source hashes](stencil-trial.json)

| Trial foil | Assumed additional aperture inset per edge | Lowest top ratio | Lowest bottom ratio | Apertures below 0.66, top / bottom |
|---|---|---|---|---|
| 100 µm | 0 µm | 0.7350 | 0.7429 | 0 / 0 |
| 105 µm | 5 µm | 0.6723 | 0.6823 | 0 / 0 |
| 110 µm | 10 µm | 0.6150 | 0.6271 | 66 / 6 |
| 120 µm | 0 µm | 0.6125 | 0.6191 | 66 / 6 |

The insets are sensitivity examples. Actual foil and aperture tolerances, paste deposition, bridging and exposed-pad voiding still require process qualification. To reproduce the alternative in a disposable worktree at this revision, run these commands from its study directory. The patch generator writes to stdout. The active board uses the baseline stencil.

```sh
python3 mechanical/compact/assembly-review/stencil-trial-patch.py > /tmp/nema14-jst-stencil.patch
git -C ../.. apply /tmp/nema14-jst-stencil.patch
bun mechanical/compact/build.ts
python3 mechanical/compact/check-cam-export.py /tmp/nema14-jst-stencil-plots --report-only
```

## Reproduction

Run from the NEMA14 JST study directory using the compact board exported with circuit-json-to-kicad 0.0.284 and the matching KiCad version (10.0.8 for this routing pass). Use the Python interpreter with the matching KiCad pcbnew module installed. The present exporter places the board center at (100, −100) mm in the POS frame.

```sh
kicad-cli pcb export pos --format csv --units mm --side both --exclude-dnp \
  -o compact-pos.csv compact.kicad_pcb
/usr/bin/python3 mechanical/compact/check-assembly-output.py \
  mechanical/compact/board.circuit.json compact.kicad_pcb compact-pos.csv \
  mechanical/compact/assembly-review --kicad-origin 100 -100
```

The routing, fabrication-process and physical assembly qualification gates remain open. These files support design review.

## Component identification on the compact board

The two-sided [assembly reference map](reference-locators.svg) locates the 39 designators provided on the component-side fabrication drawings. Each number is at the footprint center. The bottom drawing is viewed from underneath. The optional encoder capacitors are marked DNP. The PCB retains 60 component designators on its physical silkscreen, the square ts logo and the probe markings. Three designators moved to clear positions at full print size. The plotted artwork touches zero exposed lands on either face. The earlier artwork touched 52 top and 12 bottom lands. [Gerber readback](../cam-readback.json)
