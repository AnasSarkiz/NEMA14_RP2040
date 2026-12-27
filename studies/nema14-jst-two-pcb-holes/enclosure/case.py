"""Case for the ordered NEMA14 JST board (nema14-jst v0.1.29, RP2040): 31.4 x 31.4 mm, SQUARE corners, two O4.4 holes at (13,-13) and (-13,13).
Outside = the motor's 35 x 35 mm face with its 2.65 mm corner cuts, so nothing sticks out anywhere. Black, with the shop NEMA17 case's soft corners and bevels. Z = 0 is the motor's back face; +Y = USB-C edge.
 * The base is a tray: its wall goes up to the board's top face, so the board drops in and its square corner tips sit behind full, closed corners.
   The tips end 0.67 mm inside the motor's cut corner: 0.15 mm gap + a 0.52 mm wall that is that thin only at the very tip and gets thicker on both sides.
 * The lid starts at the board's top face, so it needs no notch. Three tongues reach into slots in the base wall and keep both outsides in line.
 * FOUR bolts, all through the spacer (base) into the motor. LONG, one diagonal, 2 x M3 x 35: lid + board + spacer + motor. SHORT, the other
   diagonal, 2 x M3 x 25 BUTTON head (ISO 7380, 5.7 x 1.65 mm): spacer + motor, heads sunk in the spacer under the board. The solder joint of a
   USB-C leg is on the board's underside above the short bolt at (13, 13); the low head keeps 1.5 mm from the board, a 3 mm socket head only 0.2 mm.
 * The USB-C mouths are 1.4 mm behind the case face, so the face is set back 1.0 mm round them: a plug's grip goes in and the plug seats fully."""
import json, math, os
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); REAL = json.load(open(HERE + '/bodies.json'))
_c = json.load(open(HERE + '/board-v0.1.29.circuit.json'))
PADS = []
for e in _c:
    if e['type'] == 'pcb_smtpad' and e['layer'] == 'top':
        if 'points' in e: xs, ys = [p['x'] for p in e['points']], [p['y'] for p in e['points']]
        else:
            w, h = (e['width'], e['height']) if 'width' in e else (2 * e['radius'],) * 2
            if round(e.get('ccw_rotation') or 0) % 180 == 90: w, h = h, w
            xs, ys = [e['x'] - w / 2, e['x'] + w / 2], [e['y'] - h / 2, e['y'] + h / 2]
        PADS.append((min(xs), min(ys), max(xs), max(ys)))
LEGS = [(e['x'], e['y'], e['outer_width'], e['outer_height']) for e in _c if e['type'] == 'pcb_plated_hole']      # USB-C shield legs
SOLDER_H = 0.6; GAP, GAP_Z, CAN_GAP, HOLD_GAP, LEG_GAP, PORT_GAP = 0.5, 0.5, 0.8, 0.3, 0.5, 0.4
O, MCH, PCB_H = 17.5, 2.65, 15.7; EDGE_R, TOP_CH, POCKET_CH = 2.5, 0.5, 0.4   # soft ends of the corner cuts, bevel round the top, bevel round each bolt pocket: same numbers in the CH32X035 case
ZB, ZT = 4.4, 6.0; IN = ZT + 5.8 + CAN_GAP; TOP = IN + 1.4                           # 14.0
S, CLR, COL, HEAD_D, HEAD_H, POCKET_D = 13.0, 3.6, 4.0, 5.5, 3.0, 6.0; SEAT = TOP - 0.6 - HEAD_H; BOLT_L, MOTOR_L = 35.0, 28.2
BOLTS = [(13, -13), (-13, 13)]; SHORT = [(13, 13), (-13, -13)]                                                          # long bolts / short bolts
USB = {n: ((REAL[n]['xy'][0] + REAL[n]['xy'][2]) / 2, REAL[n]['xy'][3]) for n in ('J_PD', 'J_DATA')}; USB_W, USB_H, USB_R = 8.94, 3.25, 1.0
MOUTH = max(v[1] for v in USB.values()); FACE = 16.5                                                                   # set-back face round the ports
XS = sorted(v[0] for v in USB.values()); RX0, RX1, RZ0, RZ1 = XS[0] - 6.45, XS[1] + 6.25, 3.7, 11.6                      # recess: USB-C grips up to 12.35 x 7.3 mm; stops before the +X corner, so that corner stays whole
BG, TIP, SEAM = 0.2, 0.15, 0.18; WT = ZT - SEAM; SEAT2, SHORT_L, CB_R, BH_H, BH_D = 1.2, 25.0, 3.15, 1.65, 5.7                                                              # board gap at the sides / at the corner tips; rim gap lid-base, so the lid always clamps the board; short bolts: head seat, length, counterbore radius, button head
TONGUE = [('+x', 8.5), ('-x', 3.0), ('-y', 3.0)]; TW, TT, TD = 6.0, 0.75, 1.1                                            # lid tongues: side, centre, width, thickness, depth
JST_Y, JST_W, JST_WH = -4.0, 8.4, 4.1

def grid(b): return (math.floor(b[0] * 20 + 1e-6) / 20, math.floor(b[1] * 20 + 1e-6) / 20, math.ceil(b[2] * 20 - 1e-6) / 20, math.ceil(b[3] * 20 - 1e-6) / 20)   # outwards to 0.05 mm, so a pad and its part never leave a hair between two cuts
def box(x0, y0, z0, x1, y1, z1): return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
def cyl(x, y, z0, z1, r): return cq.Workplane('XY').workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)
def poly(h, c, z0, z1):
    p = [(-h + c, -h), (h - c, -h), (h, -h + c), (h, h - c), (h - c, h), (-h + c, h), (-h, h - c), (-h, -h + c)]
    return cq.Workplane('XY').workplane(offset=z0).polyline(p).close().extrude(z1 - z0)
def outline(z0, z1): return poly(O, MCH, z0, z1).edges('|Z').fillet(EDGE_R)
def rsq(h, r, z0, z1): return cq.Workplane('XY').workplane(offset=z0).rect(2 * h, 2 * h).extrude(z1 - z0).edges('|Z').fillet(r)
def shell(xc, g, y0, y1): return cq.Workplane('XZ', origin=(0, y1, 0)).center(xc, ZT + USB_H / 2).rect(USB_W + 2 * g, USB_H + 2 * g).extrude(y1 - y0).edges('|Y').fillet(USB_R + g)
def slot_x(yc, zc, w, h, r, x0, x1): return cq.Workplane('YZ', origin=(x0, 0, 0)).center(yc, zc).rect(w, h).extrude(x1 - x0).edges('|X').fillet(r)
def board(z0=ZB, z1=ZT, hole=4.4):
    b = box(-PCB_H, -PCB_H, z0, PCB_H, PCB_H, z1)
    for x, y in BOLTS: b = b.cut(cyl(x, y, z0 - 1, z1 + 1, hole / 2))
    return b
recess = box(RX0, FACE, RZ0, RX1, O + 1, RZ1)

def tray(z0, z1):                                    # room for the board: BG at the sides, TIP at the corner tips
    h = PCB_H + BG; return poly(h, 2 * h - 2 * PCB_H - TIP * math.sqrt(2), z0, z1)
def tongue(side, c, x0, x1, w, z0, z1):
    b = box(x0, c - w / 2, z0, x1, c + w / 2, z1); return b.rotate((0, 0, 0), (0, 0, 1), 0) if side == '+x' else box(-x1, c - w / 2, z0, -x0, c + w / 2, z1) if side == '-x' else box(c - w / 2, -x1, z0, c + w / 2, -x0, z1)
# ---------------------------------------------------------------- base
base = outline(0, ZB).cut(rsq(O - 2.0, 2.0, -1, ZB + 1))
for sx, sy in BOLTS + SHORT:
    col = cyl(sx, sy, 0, ZB, COL if (sx, sy) in BOLTS else 4.6)
    base = base.union(col.intersect(outline(0, ZB)))
base = base.union(box(-9.0, -O + 0.5, 0, 9.0, -13.5, ZB)).union(box(-O + 0.5, -8.0, 0, -13.5, 8.0, ZB))              # board ledges
for xc in XS: base = base.union(box(xc - 3.2, 12.6, 0, xc + 3.2, O - 1.5, ZB))                                         # under each USB-C
for x, y, w, h in LEGS: base = base.cut(box(x - w / 2 - LEG_GAP, y - h / 2 - LEG_GAP, ZB - 1.6, x + w / 2 + LEG_GAP, y + h / 2 + LEG_GAP, ZB + 1))
for x, y in BOLTS: base = base.cut(cyl(x, y, -1, ZB + 1, CLR / 2))
for x, y in SHORT: base = base.cut(cyl(x, y, -1, ZB + 1, CLR / 2)).cut(cyl(x, y, SEAT2, ZB + 1, CB_R).intersect(box(-20, -20, 0, 20, 15.95, 20)))   # bolt hole + sunk head; a 0.55 mm wall stays towards the USB-C recess
base = base.union(outline(ZB, WT).cut(tray(ZB - 1, WT + 1)))                                                          # the tray wall
for t in TONGUE: base = base.cut(tongue(*t, PCB_H, PCB_H + BG + 0.15 + TT + 0.15, TW + 0.5, WT - TD - 0.2, WT + 1))            # 0.55 mm wall stays outside the slots
base = base.cut(recess)

# ---------------------------------------------------------------- lid
SKIN = outline(ZT, TOP).faces('>Z').edges().chamfer(TOP_CH); lid = SKIN
lid = lid.cut(rsq(O - 1.5, 2.0, ZT - 1, IN))
lid = lid.union(box(XS[0] - 7.6, 14.4, ZT, O, FACE, IN + 0.1).intersect(outline(0, 40)))                          # wall behind the set-back face
for sx, sy in BOLTS:
    near = [(math.hypot(max(b[0] - sx, 0, sx - b[2]), max(b[1] - sy, 0, sy - b[3])), h) for b, h in [(v['xy'], v['h']) for v in REAL.values()] + [(b, SOLDER_H) for b in PADS]]
    near = [(d, h) for d, h in near if d - GAP < COL]                      # parts beside the column: a slimmer round foot up to just above them, full width higher up
    rk = min([d - GAP - 0.03 for d, h in near] + [COL]); zc = ZT + max([h for d, h in near] + [0]) + 0.35; assert rk >= 2.7, rk
    print('column', (sx, sy), 'foot radius', round(rk, 2), 'up to z', round(zc, 2)) if __name__ == '__main__' else None
    col = cyl(sx, sy, ZT, zc, rk).union(cyl(sx, sy, zc, TOP, COL))
    lid = lid.union(col.intersect(SKIN))
for xc in XS: lid = lid.union(box(xc - 3.2, 9.6, ZT + USB_H + HOLD_GAP, xc + 3.2, FACE, IN + 0.1))                     # USB-C hold-down
for b in map(grid, PADS): lid = lid.cut(box(b[0] - GAP, b[1] - GAP, ZT - 0.1, b[2] + GAP, b[3] + GAP, ZT + SOLDER_H + GAP_Z)) if not (b[1] > 9 and any(abs((b[0] + b[2]) / 2 - xc) < 5 for xc in XS)) else lid
for n, v in REAL.items():
    x0, y0, x1, y1 = v['xy'] if n in USB else grid(v['xy']); g = PORT_GAP if n in USB else GAP
    lid = lid.cut(box(x0 - g, y0 - GAP, ZT - 0.1, x1 + g, 14.9 if n in USB else y1 + GAP, ZT + v['h'] + (HOLD_GAP if n in USB else GAP_Z)))
for xc in XS:
    hw = USB_W / 2 + PORT_GAP; lid = lid.cut(shell(xc, PORT_GAP, 14.0, O + 1)).cut(box(xc - hw, 14.0, ZB - 1, xc + hw, O + 1, ZT + USB_H / 2))
lid = lid.cut(box(XS[0], 13.0, ZT - 0.1, XS[1], 15.7, ZT + 1.1))                                                       # R_ENABLE between the ports: a 0.8 mm skin stays in front of it
lid = lid.cut(recess)
lid = lid.cut(slot_x(JST_Y, ZT + 1.55, JST_W, JST_WH, 0.8, O - 3, O + 1))
LED = [(REAL['D_STATUS']['xy'][k] + REAL['D_STATUS']['xy'][k + 2]) / 2 for k in (0, 1)]; lid = lid.cut(cyl(*LED, IN - 1, TOP + 1, 0.8))      # the only hole on top
DRV = REAL['U_DRV']['xy']; dcx, dcy = (DRV[0] + DRV[2]) / 2, (DRV[1] + DRV[3]) / 2
for k in range(5): lid = lid.cut(box(dcx - 3.8 + 1.8 * k, dcy - 2.6, IN - 1, dcx - 3.0 + 1.8 * k, dcy + 3.4, TOP + 1))     # driver vents: 0.8 mm slots, 1.0 mm ribs
for sx, sy in BOLTS: lid = lid.cut(cyl(sx, sy, ZT - 1, TOP + 1, CLR / 2)).cut(cyl(sx, sy, SEAT, TOP + 1, POCKET_D / 2)).cut(cq.Workplane(obj=cq.Solid.makeCone(POCKET_D / 2, POCKET_D / 2 + POCKET_CH, POCKET_CH, cq.Vector(sx, sy, TOP - POCKET_CH))))
for t in TONGUE: lid = lid.union(tongue(*t, PCB_H + BG + 0.15, PCB_H + BG + 0.15 + TT, TW, WT - TD, ZT + 1.0))              # 0.15 mm to the slot's outer face
def short(x, y): return cyl(x, y, SEAT2 - SHORT_L, SEAT2 + 0.01, 1.5).union(cyl(x, y, SEAT2, SEAT2 + BH_H, BH_D / 2))
def bolt(x, y): return cyl(x, y, SEAT - BOLT_L, SEAT + 0.01, 1.5).union(cyl(x, y, SEAT, SEAT + HEAD_H, HEAD_D / 2))
vol = lambda s: round(s.val().Volume(), 4) if s.solids().size() else 0.0
if __name__ == '__main__':
    import trimesh
    P = HERE + '/print/NEMA14-JST-v5-'
    lp = lid.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, TOP))
    for n, s in (('base', base), ('lid', lp)):
        cq.exporters.export(s, P + n + '.stl', tolerance=0.01, angularTolerance=0.1); cq.exporters.export(s, P + n + '.step'); m = trimesh.load(P + n + '.stl')
        print(n, 'solids', s.solids().size(), 'valid', s.val().isValid(), 'watertight', m.is_watertight, m.extents.round(2))
    ref = outline(-1, 40); print('outside the motor outline:', vol(base.cut(ref)), vol(lid.cut(ref)), ' base/lid overlap', vol(base.intersect(lid)))
    parts = {n: (shell((v['xy'][0] + v['xy'][2]) / 2, 0, v['xy'][1], v['xy'][3]) if n in USB else box(*v['xy'][:2], ZT, *v['xy'][2:], ZT + v['h'])) for n, v in REAL.items()}
    allp = board()
    for s in parts.values(): allp = allp.union(s)
    for d in ((0, 0), (.1, .1), (-.1, -.1), (.1, -.1), (-.1, .1)):
        q = allp.translate((*d, 0)); print('board moved', d, 'lid', vol(lid.intersect(q)), 'base', vol(base.intersect(q)))
    print('bolts vs case', [vol(bolt(*b).intersect(lid.union(base))) for b in BOLTS], 'vs board', [vol(bolt(*b).intersect(board())) for b in BOLTS])
    legs = None
    for x, y, w, h in LEGS: l = box(x - w / 2, y - h / 2, ZB - 1.0, x + w / 2, y + h / 2, ZB); legs = l if legs is None else legs.union(l)
    print('short bolts vs case', [vol(short(*b).intersect(lid.union(base))) for b in SHORT], 'vs board', [vol(short(*b).intersect(board())) for b in SHORT], 'vs USB legs (1.0 mm with solder)', [vol(short(*b).intersect(legs)) for b in SHORT], 'head to leg', round(short(*SHORT[0]).val().distance(legs.val()), 2))
    print('into the motor: long', BOLT_L - SEAT, 'short', SHORT_L - SEAT2)
    print('clamp area on board', [round(vol(lid.intersect(cyl(x, y, ZT, ZT + 0.2, COL)).cut(cyl(x, y, 0, 20, 2.2))) / 0.2, 1) for x, y in BOLTS], 'mm2')
    print('mouth', MOUTH, 'behind recess floor', round(FACE - MOUTH, 2), 'board corner inside motor corner', round((2 * O - MCH - 2 * PCB_H) / math.sqrt(2), 2))
