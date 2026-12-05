# NEMA14 JST component, schematic and routing audit

[Seven-sheet schematic PDF](schematic.pdf) · [Motor assembly and copper](motor-routing.md) · [Frozen NEMA14 WAGO source](https://github.com/AnasSarkiz/NEMA14_RP2040_V2/tree/1bedc87e95d88da2487e9e01c44a7dc101105816)

The compact board carries all 106 WAGO component references and all 70 logical nets. The comparison uses the WAGO package entrypoint `index.circuit.json`, Git blob `260e45abd917e1b8f193845ebe09d6bf29c17904`. Every resistor, capacitor, inductor, IC and other retained component matches its manufacturer and supplier part and recorded electrical values. The three substitutions are J_MOTOR (250-204 to SM04B-SRSS-TB) and both USB-C receptacles (USB4145-03-0070-C to TYPE-C-31-M-12). The four motor contacts remain 1 black A+, 2 green A−, 3 red B+, 4 blue B−. The SH hold-downs are mechanical.

Each new USB receptacle combines two pairs of VBUS contacts and two pairs of ground contacts on shared solder lands. Expanding these lands into their mating-face contacts gives the same power, ground, CC, data and NC assignment on both designs. The physical PCB therefore has 336 connected pin assignments instead of 344. All four shell tabs on each USB are grounded in the netlist. U_ENCODER and its two top capacitors are DNP. The seven bottom probe pads are exposed copper. There are 96 fitted bodies. [Repeatable part and pin comparison](check-wago.py)

The native board build calls the same functional-sheet preparation used by the [RP2040 reference](https://github.com/AnasSarkiz/NEMA14_RP2040/blob/7796b3693d37446b3e98d322dab3651b43ae8b95/scripts/prepare-schematic.ts), including the additional inline-current sheet from the frozen WAGO design. The generator reads this board’s live native symbols and pin metadata and emits seven A4 sheets. Every reference has one symbol. All 336 assigned pins reach their own named network through drawn conductors or net labels, and 36 unused electrical pins have explicit NC marks. The two JST hold-downs are omitted from the electrical symbol. The checks cover component-symbol overlaps, pin numbers, wire intersections, junctions and label continuity. Notes identify the actual USB and JST parts, current-sense channels, encoder population and development status. [Schematic verification](check-drawing.py)

## Copper and placement

The independent copper check connects every assigned pad on 40 of 70 named nets. 30 nets still contain separate copper islands. The native board contains 293 trace records and 142 through vias, with a clipped GND reference on inner1. Each via uses a 0.60 mm land and a 0.30 mm drill. [Copper continuity and every open pad group](copper-audit.json)

An independent polygon check finds no shorts, copper-spacing failures, drill-spacing failures, board-edge violations or screw keepout incursions. The 96 fitted body bounding boxes have zero volumetric overlaps. Both USB receptacles have the expected 0.72 mm native courtyard overhang at the mating edge. The closed-case connector and service-tool tests cover 37 collision-free sweeps. Physical kit fit and the motor rear attachment still require measurement. [Native placement](placement.json) · [Service motion](reach-checks.json)

The 31.4 mm board passes 25 of 59 electrical placement-distance targets. The assembly check moved the crystal clear of the USB center web. Both driver sense resistors pass the 4 mm pad-distance target. Their proposed wide return paths to the driver exposed pad still measure 5.386 and 6.083 mm against the 5 mm target. The critical routing gate also requires the two wide ground returns, Kelvin pickups and a continuous USB reference. Fabricator stackup, impedance and CAM checks remain open. [Placement distances](locality.json) · [Critical routing results](critical-routing.json)

From this study directory, run `npm run source:check`, `python3 mechanical/compact/check-wago.py` and `python3 mechanical/compact/check-drawing.py`. Run `python3 scripts/inspect-copper.py mechanical/compact/board.circuit.json /tmp/nema14-copper.json` for full connectivity and clearance. It exits nonzero while physical nets remain open. The geometry checks use the compact geometry requirements.


## Independent KiCad export checks

KiCad 10.0.8 checked the PCB and project emitted by circuit-json-to-kicad 0.0.230. It reported zero shorting items in both runs. The converter’s cached fill produced 110 unconnected items. Refilling the same zones produced 86. Each KiCad item counts an outstanding physical connection, so this count uses a different unit from the 30 open logical nets in the native check.

The refilled export still reports 43 copper-to-edge errors and three keepout errors. The source specifies 0.25 mm edge clearance. The emitted project omits that setting, and KiCad reports a 0.50 mm requirement. The keepout findings identify the power USB footprint and two non-plated holes. Silkscreen and dangling-via findings also require review. No rule overrides or DRC exclusions were applied. [Exported rules and finding counts](kicad-drc-summary.json)

From the study directory, run `python mechanical/compact/check-kicad-export.py /path/to/new-review-directory` with Bun, the locked project dependencies and KiCad CLI installed. This creates the review PCB, project, two full DRC reports and a summary. The command returns a failing status while findings remain.
