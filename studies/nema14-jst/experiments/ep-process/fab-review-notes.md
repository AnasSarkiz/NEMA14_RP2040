# NEMA14 JST — REVIEW ONLY, DO NOT FABRICATE

This isolated coupon is not the controller. No manufacturing process is approved.

Select only EP_TV1, EP_TV2, EP_TV3 and EP_TV4 in SELECTIVE-FILL.csv, drill tool T10, nominal CAD hole0.30mm, proposed land0.75mm. Coupon origin is EP centre(0,0); do not use mapped controller coordinates with coupon Gerbers. A future controller package must regenerate its own XY/tool manifest. Never select every0.30mm via by diameter.

Proposed process for these four only: mechanical through drilling and barrel plating, nonconductive epoxy fill, cure, planarize, copper cap, ENIG. Top EP solderable; bottom via pads mask-covered. Fill/cap/flatness are not encoded in pcb_via or Excellon. Do not remove the plated drilling operation merely because a finished via is capped. Do not treat an open, tented or soldermask-plugged hole as equivalent.

Requested review targets, NOT approved specifications: surface copper cap≥5µm; local cap depression/protrusion≤25µm relative to surrounding EP copper. Confirm actual hole/tool/finished-size tolerances, minimum barrel/cap copper, registration, annular rings, voiding/fill integrity, inner-layer insulation and exact process availability/cost. Generic127/50µm recess/protrusion statements are not this QFN's acceptance limits.

Proposed stencil: four1.25mm squares, centres(±0.725,±0.725)mm,0.12mm foil;62.99% nominal aperture coverage. This is a labelled CAM adapter, not native JSX paste or approved assembly data. Actual solder contact, void distribution, paste/reflow and EP X-ray criteria need agreement for A4988SETTR-T.

The intended future four-layer stack is a screening reference, not an order selection. Obtain technical confirmation of the exact stack/process and assembly tier. Before any release, inspect production copper on all four layers, mask on both sides, paste, plated drill and the XY fill-selection drawing together. No supplier has been contacted.

## Fabricator process screening for the compact board

JLCPCB documents nonconductive epoxy fill followed by copper capping. It accepts a drawing or note identifying individual vias and recommends holes no larger than 0.50 mm for this process. The coupon’s four 0.30 mm CAD drills meet that initial size recommendation. Its proposed land diameter, cap thickness, surface flatness, solder stencil and assembly tier still need review against the selected stackup. [JLCPCB via covering guide](https://jlcpcb.com/help/article/pcb-via-covering)

CircuitHub’s standard quoting workflow offers nonconductive resin fill and flat surface plating. Its Grid Proto tier excludes fill and cap and controlled impedance. [CircuitHub via-in-pad process](https://docs.circuithub.com/board/via-in-pad) · [Grid Proto requirements](https://docs.circuithub.com/getting-started/designing-for-circuithub#designing-for-grid-proto)

For the current compact driver footprint, the 0.60 mm off-pad via land overlaps a solder land by at least 0.074 mm when approached with a 0.60 mm return. Resolve the process choice before committing production vias or assigning the USB differential geometry. Regenerate the selective-fill drawing from the final controller coordinates. [Compact footprint measurement](../../mechanical/compact/return-via-window.json)

## Selective via fill for the final NEMA14 JST controller

- [ ] Freeze the copper revision. Record its commit and the hashes of the plated drill, top and bottom copper, both mask layers and both paste layers. Audit each candidate bore against those plots and record its net, layer span, tool, plotted X/Y and reason for selection. Drill diameter alone cannot identify the selected holes. The two-hole motor-driver overlay and the count of bores intersecting paste describe earlier review evidence.
- [ ] Generate the auxiliary `sk` layer from that final selection in the plated drill file’s units and origin. Read both files back. Every marker must match exactly one selected plated drill and every selected drill must have exactly one marker. Keep the plated hits in the drill file.
- [ ] In the handoff remarks, name the actual `sk` file and specify selective nonconductive epoxy fill, planarization and plated copper caps at the marked locations. JLCPCB requires the layer name and its purpose for selective fill on FR-4. [JLCPCB Gerber preparation guide](https://jlcpcb.com/help/article/gerber-files-preparation)
- [ ] Before ordering, compare the fabrication engineering file with the selected-hole manifest. Confirm the exact holes and written support for epoxy fill with planar plated caps on this four-layer build, including the accepted cap flatness and stencil. Keep fabrication on hold until both the selection and process agree.
