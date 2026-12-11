# NEMA14 JST regulator and USB fanout

The RP2040 regulator output, DVDD50 and C_DV50 now share one continuous top-layer copper region. The regulator's own C_VREG_OUT remains isolated. This development placement moves R_DP, C_DV50, C_USB and C_IO49. All 106 WAGO designators and their physical pin functions pass the existing comparison, including the approved connector substitutions. The 96 fitted components stay on top. The DNP encoder and seven bare probes remain on the bottom.

| Independent measurement | Accepted control | Current development board |
|---|---:|---:|
| Fully connected nets | 52 / 70 | 52 / 70 |
| Separate 1.1 V copper groups | 5 | 4 |
| KiCad unconnected items after refill | 45 | 44 |
| Previously joined terminal groups lost | 0 / 115 | 0 / 115 |
| Native and plotted shorts / copper-clearance violations | 0 / 0 | 0 / 0 |
| Plated through vias, all 0.30 mm drill and at least 0.45 mm land | 183 | 184 |
| USB segments spanning continuous ground at their full width | 17 / 17 | 15 / 15 |
| Top / bottom paste apertures | 355 / 0 | 355 / 0 |

The shorter MCU D+ fanout uses fewer segments. The new 3.3 V via at (9.167, 3.120) mm clears the nearest plotted mask opening by 0.06193 mm at nominal dimensions. KiCad 10.0.8 reports 116 footprint-library warnings. The 21-branch offline Capacity Autorouter 0.0.1169 request stopped at the output-capacitor-to-regulator connection in its static reachability check. It emitted no routed output. The saved manual corrections on the four-part placement are independently verified in native copper and Gerbers. The input SRJ and unmodified solver response are in the review archive.

Both USBs and the JST retain their enclosure interfaces. The 96 fitted supplier envelopes clear the fastened enclosure and each other in the model. The 37 closed-case motion checks pass. The specified 12.7 mm and 13.0 mm USB bodies leave 1.95 mm between them when seated. The motor drawing verifies shaft-face threads only. Rear mounting, cable handling and physical fit require first-article measurements.

The remaining 18 open nets include the regulator output capacitor, USB data, motor winding connections and shunt pickups. Power-return and Kelvin checks still fail, and the USB stackup and fabrication process remain unqualified. These plots support electrical review only.

[PCB top SVG](pcb-top.svg) · [3D assembly model](assembly-model.zip) · [Measurements](results.json) · [Router request, native and plotted measurements, Gerbers, Excellon and DRC](routing-review.zip)

![Installed and open-case views of the compact PCB with the motor](assembly.png)
