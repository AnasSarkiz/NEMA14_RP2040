# NEMA14 JST pad entries

![Top copper and native trace centerlines before and after](pad-entries.png)

Four top traces now reach the geometric centers of their lands at the original 0.45 mm width. Each extension starts at the old endpoint, retaining the copper that already carried current. No via or layer transition was added.

| Land | Net | Old endpoint distance to center (mm) | Trace overlap with land before → after (mm²) |
| --- | --- | ---: | ---: |
| C_VM pin 2 | GND | 0.514 | 0.0055 → 0.1946 |
| C_BUCK_IN pin 1 | LOGIC_IN | 1.144 | 0.0348 → 0.5346 |
| J_MOTOR pin 2 | A_MINUS | 0.897 | 0.0242 → 0.3850 |
| J_MOTOR pin 4 | B_MINUS | 0.890 | 0.0260 → 0.3858 |

The screen measured 338 explicitly port-bound top SMT trace ends against their actual land polygons. 178 were more than 0.05 mm from the center. Offset alone does not identify a weak join. The overlap column measures the original incoming segment swept at its design width, including its new extension in the after column, intersected with the land. Multiple paths to the same land can carry additional copper. The supplied screenshot lacks a component reference.

The direct full-width extensions screened at U_DRV pins 24 and 26 would leave just 0.115 and 0.111 mm respectively to neighboring copper. The board requires 0.150 mm. Both original entries remain under review for a local breakout change. No radiated or conducted emissions measurement has been performed.

## Artwork comparison

The signal-via-escapes replay is the routed board entry point. The before and after Circuit JSON SHA-256 values are respectively `fb17c5ed6a15a673c9fb257bd1d6b2aec2297093e46b4a3292a01237a38c50b9` and `0e7449863e5407740acb5a84fd46737a9efc3897e27a60d0160880d9a1b551dd`. Local comparisons held the published ground-plane serialization fixed. Only four native trace records changed. Polarity-composed Gerbers added 0.14027 mm² of top copper and removed 0 mm². The 13 other plots and drill files matched after timestamp normalization.

| Check | Result |
| --- | --- |
| Native four-layer geometry and Gerber readback | 70/70 nets connected, zero shorts, zero clearance findings and zero disconnected reference groups |
| Via geometry | 272 matched through drills, 0.30 mm holes and at least 0.45 mm design pads |
| USB and shunts | Both ESD bridge tests pass, 32/32 USB segments have full-width ground reference, both shunt returns and Kelvin paths pass |
| Ground width | All 329 previously qualified pairs remain joined at 1.00 mm |
| Population | 96 fitted parts on top, underside encoder and probes unpopulated, zero underside paste |
| KiCad 10.0.3, pinned converter, fresh refill | Before and after each report zero unconnected items and zero shorts. Both exports report 89 edge-rule and three keepout errors and 108 footprint-library warnings |
| Fabrication hold | Five top via bores intersect mask openings, three intersect paste. The fabrication stack and USB impedance require qualification |
