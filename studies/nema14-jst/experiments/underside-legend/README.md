# NEMA14 JST underside assembly references

This is an isolated plot comparison for the compact board. The six full reference names and their original footprint associations are retained in the underside assembly drawing. Each has a numbered locator centred on its actual component and a matching full name in the drawing margin. The printed underside retains the probe labels, square ts logo and footprint graphics. The design tradeoff is that identifying these six components on hardware requires the assembly drawing.

On the draft board, silkscreen touches 11 underside lands and extends beyond the board edge. Across both faces, body placement and electrical net membership are independent of these print findings. On top, the worst affected footprint is the buck input capacitor. Plotting each component’s legend separately showed that C_ENCODER_BULK and Q_STATUS_G cross its pin 1. C_ENCODER_BULK and C_VM_SENSE cross its pin 2. Its own outline clears both lands.

The trial clears all 11 underside lands. Ink on exposed copper fell from 0.642134 mm² to zero and the 0.154340 mm² of underside ink outside the outline was eliminated. The other 13 plots matched after creation timestamps were removed. The top still has 49 affected lands. The board and assembled preview keep their existing artwork pending integration.

From the study directory, run the following in an environment with the project’s Bun and CAM dependencies. The output directory must be new.

```sh
bun experiments/underside-legend/plot.ts mechanical/compact/board.circuit.json /tmp/nema14-legend
python mechanical/compact/check-cam-export.py /tmp/nema14-legend/control-readback --report-only \
  --preserve-joins mechanical/compact/connected-terminal-groups.json
python experiments/underside-legend/verify.py /tmp/nema14-legend \
  /tmp/nema14-legend/control-readback/cam-readback.json /tmp/nema14-legend/control-readback .
```

The verifier compares all 15 plot files to the measured control, then compares trial against control after normalizing creation timestamps. It reads back the two changed layers, checks the six pairs of locators and index entries, and measures bottom ink against the outline and exposed copper in 2 mm tiles. The electrical results come from the control whose four copper, two mask, two paste and two drill plots are identical to the trial. [Measured results](measurements.json)
