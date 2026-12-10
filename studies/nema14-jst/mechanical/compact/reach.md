# NEMA14 JST closed-case connector access

Both straight USB plugs can translate through the fastened CAD assembly while the standard JST housing and its slim tool move on the adjacent face. Two 12.7 mm grips retain the requested 2.0 mm separation under the stated allowances. Two 13.0 mm grips pass the openings but fall below that spacing target. No kit cable SKU or physical sample was available. The preview places the plug shoulders 0.425 mm behind the front of the native shell model; electrical engagement, release force and grip on an actual cable require measurement.

![Fastened assembly with both USB plugs seated, JST withdrawn and each USB individually removed](reach-access.png)

## What was checked

The checks use the exported shell, short and long screws, sleeves and bench receiver, the native PCB, neighboring fitted part bounds and the actual C165948 receptacle coordinates. Each plug translates continuously 12 mm along +Y for withdrawal and along the same line for insertion. The tests cover each plug with its neighbor fixed, both moving independently, and both orders for the mixed pair. The plain JST housing, four leads and tool sweep +X with 10 mm of housing travel and 25 mm of tool approach. Broad top/bottom pinch blocks travel with the USB plugs. Thirty-seven solid intersections are empty with the drawing-based motor envelope and installed leads. The receiver-to-motor gap is 1 mm. Rear attachment and lead exit remain conditional. An oversize 14 × 9 mm USB body produces 36.005 mm³ of interference. The receptacle is excluded from its own pilot test because those parts intentionally mate. The mating metal envelope is 8.28 × 2.43 × 6.75 mm. The unknown cable-shoulder profile is conservatively rectangular. [Executable checks](reach-check.py) · [All results and solid sections](reach-checks.json) · [C165948 receptacle](https://www.lcsc.com/product-detail/C165948.html)

| Straight USB body | Published W × H × D, mm | Cable OD / bend R, mm | Minimum side / vertical clearance per side, mm |
|---|---:|---:|---:|
| Lindy 36902 | 12.7 × 7.3 × 30.8 | 4.8 / 48 | 0.20 / 0.40 |
| Lindy 36903 | 13.0 × 7.75 × 41.0 | 5.4 / 27 | 0.05 / 0.175 |
| Screening control | 12.7 × 7.8 × 41.0 | 5.4 / 48 | 0.20 / 0.15 |

The Lindy dimensions describe catalog examples. The 12.7 × 7.8 mm control combines conservative dimensions. Neither Lindy cable was identified as the kit cable. The solids bound a straight cable or an upward planar bend at its listed radius. The test keeps both cable centerlines in their individual X planes. Sideways bends, right-angle plugs, the external mount and overmold taper/strain relief need the actual installation. [Lindy 36902](https://int.lindy.com/cables-adapters-c1/usb-c449/1-5m-usb-3-2-usb-c-to-c-cable-20gbps-4k60-100w-pd-anthra-line-p11703) · [Lindy 36903](https://int.lindy.com/cables-adapters-c1/usb-c449/2m-usb-3-2-usb-c-to-c-cable-20gbps-4k60-100w-pd-anthra-line-p14926)

## USB panel and grip

The port centers stay at X −4.75 / +10.35 mm. The fitted C165948 shells reach Y16.591 mm, 0.909 mm inside the case. The preview and pocket use a deeper shoulder datum at Y16.166 mm. The collision tests cover the full 0.425 mm between these datums for either plug, plus its 12 mm travel. The revised pockets are 14.10 × 9.10 mm, formerly 13.40 × 8.00 mm. They extend 0.75 mm behind the deeper shoulder datum, formerly 0.22 mm. Assume 0.15 mm material encroachment per cut edge, ±0.20 mm common board-to-case registration, ±0.10 mm individual receptacle placement, +0.10 mm overall plug width/height and an extra 0.10 mm shoulder setback. These are screening allowances, pending process and cable measurements. The shoulder retains 0.20 mm axial reserve to the panel step and 0.266 mm to the PCB edge.

| Seated pair | Nominal body gap | Minimum gap with independent placement and size allowances |
|---|---:|---:|
| 12.7 + 12.7 mm | 2.40 mm | **2.10 mm** |
| 12.7 + 13.0 mm | 2.25 mm | **1.95 mm** |
| 13.0 + 13.0 mm | 2.10 mm | **1.80 mm** |

For measured bodies, **12.90 mm each** is the limit for two equal grips to retain 2.00 mm. For unequal measured widths the sum must be ≤25.80 mm. An individual measured grip up to 13.00 × 8.00 mm retains 0.10 mm running clearance on each side of its pocket under the case/placement assumptions. Zero-clearance geometric limits are 13.20 × 8.20 mm. Printed pockets and soldered positions must be measured before applying these limits.

Pinch each plug on its top and bottom broad faces. Each modeled finger pad is 12 mm wide × 12 mm long × 5 mm thick, beginning 6 mm outboard of the modeled shoulder. The rectangular pad clears a bench plane at Z0 by only 0.10 mm in the worst screen. A flush surrounding fixture, thicker finger or gloved hand can prevent this grip. Recess the fixture edge or leave unobstructed space underneath the overmolds. The drawings give overall connector length; measure actual rigid purchase and strain-relief start. The gap between grips is for separation. Measure kit plugs fully seated in the bare PCB, then confirm that they reach the same datum and latch in the closed case.

The panel retains a measured 1.00 mm nose between openings, backed by a 2.70 mm rib. If both web faces lose 0.15 mm of material, those widths fall to 0.70 / 2.40 mm. At the DATA shoulder the **outer corner ligament is zero**. The modeled load path uses a 1.919 mm corner return in the X15.0–17.5 slice at Y15.2, Z9.5, and 1.75 / 4.95 mm upper/lower rails at X13.8, Y16.5. The board land and opposite stop react insertion load. Printed ligament strength, fatigue and solder-joint strain remain bench checks.

## JST housing and tool

The 5 × 5 × 2.8 mm SHR-04V-S housing seats 0.468 mm inside the wall. Grip 1.65 mm of its plastic with opposed 0.55 × 1.20 mm jaw tips. The inward shoulders push on the plastic rim. Each jaw opens 0.25 mm for release. The modeled wire-to-shoulder gap is 0.25 mm nominal. Smooth jaws must grip without slipping or squeezing the crimps. Extraction force, molded details, wire sizes and slack require a physical sample. The optional wider tabbed SHR-04V-S-B is outside this screen. [JST housing and header drawings](https://www.jst.com/wp-content/uploads/2025/06/eSH.pdf#page=2)

| JST access feature | Earlier case | Current case |
|---|---:|---:|
| Housing throat, R0.20 | 5.8 × 3.6 mm | **6.5 × 4.3 mm** |
| Local open-jaw relief, R0.15 | 7.4 × 2.2 mm | **8.1 × 2.5 mm** |
| Worst housing corner under expanded allowance | −0.295 mm | **+0.200 mm** |
| Worst open jaw under expanded allowance | — | **+0.150 mm** |

The old 0.059 mm corner clearance assumed 0.10 mm edge loss and ±0.20 mm pose. It is smaller than ordinary print variation. The expanded screen allows 0.15 mm loss on every cut edge, ±0.30 mm axis registration, 0.20 mm overall molded housing growth and 0.05 mm per jaw edge. The next smaller 6.4 × 4.2 mm throat gives 0.129 mm at the corner. The new cut removes 31.90 mm², 71.6% less area than the earlier finger opening. The local seam drops 0.35 mm to retain 1.10 mm of lower wall. There is 4.20 mm of material above the opening. These allowances are engineering assumptions; nozzle, stock, orientation, printer and post-processing govern actual capability. The revised closing bridge reaches 3.08 mm in the layer screen. [Printer guidance](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135) · [Layer results](flat-checks.json)

## Fit gauge and bench check

The two gauge pieces are sections of the actual cover and tray. They preserve both perpendicular port faces, the central web, the corner return and the nearest screw seats. Print floor/crown down, using the intended case settings. The unpowered coupon PCB matches both mounting holes, both USB footprints and the JST footprint (44 native features). Use the gauge for aperture, web and tool trials. Use the full enclosure and all four screws for final access and load testing. [Gauge cover](reach-cover.stl) · [Gauge tray](reach-tray.stl) · [Coupon PCB](coupon.tsx) · [Coupon feature check](coupon-check.json)

1. Record actual widths, heights, seated shoulder setback and accessible grip length for both kit cables. Measure the printed windows, web, rails and tool tips. Compare latched depth with a bare-board measurement.
2. With each neighbor seated, connect and disconnect PD, DATA and then the plain JST. Grip the JST housing. Watch for side loading, whitening, shell flex, jaw slip or wire contact. Verify USB continuity and latch retention.
3. Repeat on the intended motor fixture and routing. The rear threads, lead exit, encoder and bench clearance still need measurement. The drawing verifies M3 threads only on the shaft face. Under the assumed four-wire path allow about 12.93 mm outside +X while seated, 22.93 mm through withdrawal and approximately 39 mm for the fully retracted tool from the case face.

## Fixed-exit harness release check

The compact PCB uses the side-entry JST SM04B-SRSS-TB(LF)(SN), paired with the plain SHR-04V-S housing. In the native top view, pin 1 is at board Y −5.500 mm and pin 4 at −2.500 mm. Pins 1 through 4 connect to A+, A−, B+ and B−. The housing approaches the +X wall. Identify cavity 1 by its molded mark before checking continuity. Mating-face and wire-entry views are opposite. [JST SH drawing, contact and numbering](https://www.jst.com/wp-content/uploads/2025/06/eSH.pdf)

StepperOnline drawing A7902 Rev 2 for 14HM11-0404S-C14 specifies 50 ± 10 mm from the motor side face to the housing mating face. The 5 mm housing is included. The rendered 40.73 mm exposed-wire curve would require about 45.73 mm on that datum before allowing any withdrawal. The Rev 2 drawing shows the lead centered on the motor side and exiting toward the rear. The exact axial exit, individual core positions and their tolerances still require measurement. Only the shaft-face M3 pattern is dimensioned. The installed rear assembly uses the conditional receiver.

The [fixed-exit check](check-fixed-harness.py) keeps the motor exit at (17.6, 0, −11) mm in the receiver frame. The four cores fan out at 1 mm pitch on both ends. Each core keeps its length as the plug moves. The screen retains the assembly model's 6 mm bend radius, 0.4 mm insulated-wire radius and 7 mm straight behind the housing. These are model assumptions. Two tangent circular arcs permit the loop to change shape. For a 3 mm straight at the motor, this family needs **43.330 mm seated and 49.929 mm at 10 mm withdrawal**, including the housing. Even allowing the bend to start at the motor face requires 41.780 and 49.508 mm respectively.

| Drawing length | Seated | At 10 mm withdrawal | Largest outboard projection beyond the +X case face |
| --- | --- | --- | --- |
| 40 mm | 1.780 mm short even with zero motor-end straight | 9.508 mm short under that same assumption | No valid loop in this screen |
| 50 mm | 9.721 mm motor-end straight | 3.424 mm motor-end straight, only 0.071 mm of total length above the 3 mm-straight screen | 22.933 mm including insulation |
| 60 mm | 16.073 mm motor-end straight | 19.721 mm motor-end straight | 26.221 mm including insulation |

All lengths are nominal. The projection is the largest of 101 positions at 0.1 mm travel intervals. The four-core straight-line projection onto the YZ plane bounds the separation from all longitudinal jaw positions. The minimum nominal separations are 0.142 mm to the jaw shoulder, 0.466 mm to the tip, 0.274 mm to the handle and 0.181 mm between insulated cores. The 37 existing rigid-solid checks above still apply to their original leads and plug solids. The actual exit grommet, harness twist, clamp/fixture, slack retention, toleranced jaw contact and physical wire stiffness are outside this new model.

- [ ] On an actual minimum-length harness, measure exit center, grommet protrusion, housing length, bend and available straight at both ends. With both USB plugs seated, lid closed and all four screws installed, use the housing tool to seat and withdraw the JST through 10 mm. Check for tension, pinching, rubbing, contact pull-back and adequate space for the long sample's slack. Qualify a revised lead path or installation if the 40 mm unit cannot pass.
- [ ] Verify the keyed cavity order against the unpowered motor's two winding pairs and the four board pads. Verify winding polarity separately on an identified motor, then perform a current-limited powered direction/phase test.
- [ ] Identify the actual contact, conductor at the crimp, insulation diameter and any transition. Rev 2 specifies AWG 26 leads. JST lists AWG 32–28 and 0.4–0.8 mm insulation for SSH-003T-P0.2-H. Direct AWG 26 termination is outside that catalog range. Inspect the terminations and strain relief and verify retention on a first article. [JST contact specification](https://www.jst.com/wp-content/uploads/2025/06/eSH.pdf#page=2)

Run `python mechanical/compact/check-fixed-harness.py BOARD.circuit.json` from the study directory on the routed native board.
