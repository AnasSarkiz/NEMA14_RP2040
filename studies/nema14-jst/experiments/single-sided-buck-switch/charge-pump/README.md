# NEMA14 JST single-sided charge-pump routing experiment

The 31.4 mm board has 96 fitted parts on top. The underside carries an unpopulated AS5600 and seven bare test pads. The two encoder capacitor footprints are DNP on top. The checked placement CSV matches the parent exactly. Front stencil readback counts 355 apertures. Bottom stencil readback counts zero.

The 2.899 mm top trace connects U_DRV.CP1 to C_CP.pin1 at 0.30 mm nominal width. Moving the neighbouring C_VREG ground via to (−0.824, −15.188) mm retains its connection to the inner1 plane. The via has a 0.45 mm pad and a 0.30 mm drill. The second charge-pump net, CP2, remains open. Straight and detoured top paths in either capacitor orientation, plus a two-via search capped at 8 mm, did not establish a qualified pair.

**Full manufacturing acceptance fails.** The Gerbers and native copper agree on 34 complete nets and 36 open nets. Neither reported a short or copper-clearance violation. All 121 vias have matched 0.30 mm drills and at least 0.45 mm pads. KiCad reports 109 unconnected items and 116 supplier library warnings. The previously tested regulator-to-inductor route still measures 0.549985 mm at its narrowest plotted section. The copper comparison to the switch experiment changes only traces and vias.

Apply switch-and-pump.patch on its own to the project root at 2fa2fd82e33f79e57696d2f5a616f9f11696446a. It includes the regulator-to-inductor route and first charge-pump route. Run the existing single-sided source build, placement, native copper, Gerber and KiCad checks against the generated board. The raw readbacks accompany the patch. The default design and conditional two-return motor experiment each have their own verification state.
