# NEMA14 JST assembly review

The compact board has 96 fitted placements across 44 manufacturer and supplier part combinations. There are 58 top-side and 38 bottom-side placements. The seven probe pads, optional encoder and two encoder capacitors are excluded from the fitted BOM. The [verification record](verification.json) identifies the exact compact Circuit JSON by SHA-256.

- [Fitted BOM](fitted-bom.csv) gives quantity, designators, manufacturer part number and LCSC code.
- [Placement file](placements.csv) uses millimeters from the board center and the native CAD rotation viewed in board coordinates. KiCad POS agrees on both sides for every fitted designator. Machine-specific reel rotations still need assembly review.
- The source-to-KiCad comparison matched 374 conductive lands by reference, pin number, physical center, copper side or plated-through type, and assigned net. There are 336 assigned and 38 unassigned lands. KiCad's raw POS includes 16 additional unnamed paste-only footprints. The placement export filters those entries. Copper continuity is measured separately in the [Gerber readback](../cam-readback.json).

## Bootstrap capacitor rating

The inherited circuit assigns 35 V to the 100 nF bootstrap capacitor. The specified Samsung CL05B104KO5NNNC, LCSC C1525, is rated 16 V. The capacitor connects between BST and SW. The regulator datasheet specifies an absolute limit of +6 V from BST to SW and recommends 100 nF in this position. The BOM retains the identified part and the discrepancy in the inherited 35 V field remains explicit. Physical switching waveforms and component derating remain release checks. [Exact capacitor listing](https://www.lcsc.com/product-detail/_Samsung-Electro-Mechanics-CL05B104KO5NNNC_C1525.html) · [AP63203 electrical limits and capacitor guidance, pp. 4 and 14](https://www.diodes.com/datasheet/download/AP63200-AP63201-AP63203-AP63205.pdf)

## Reproduction

Run from the NEMA14 JST study directory using the compact board exported with circuit-json-to-kicad 0.0.284 and KiCad 10.0.3. Use the Python interpreter with the matching KiCad pcbnew module installed. The present exporter places the board center at (100, −100) mm in the POS frame.

```sh
kicad-cli pcb export pos --format csv --units mm --side both --exclude-dnp \
  -o compact-pos.csv compact.kicad_pcb
/usr/bin/python3 mechanical/compact/check-assembly-output.py \
  mechanical/compact/board.circuit.json compact.kicad_pcb compact-pos.csv \
  mechanical/compact/assembly-review --kicad-origin 100 -100
```

The routing, fabrication-process and physical assembly qualification gates remain open. These files support design review.
