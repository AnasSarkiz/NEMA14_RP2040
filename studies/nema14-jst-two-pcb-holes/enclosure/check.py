"""Extra checks on the finished case: real cables, motor plug, bolts at the motor's hole tolerance, smallest gaps, motor screw heads."""
import case as C, cadquery as cq
V = C.vol; case = C.lid.union(C.base); zc = C.ZT + C.USB_H / 2
def plug(xc, w, h, dx=0, dz=0):                      # fully seated: metal shell 6.65 long, its shoulder 0.45 in front of the mouth
    y0 = C.MOUTH + 0.45; g = C.box(xc - w / 2 + dx, y0, zc - h / 2 + dz, xc + w / 2 + dx, y0 + 20, zc + h / 2 + dz)
    return g.union(C.box(xc - 4.17 + dx, y0 - 6.65, zc - 1.2 + dz, xc + 4.17 + dx, y0, zc + 1.2 + dz))
for w, h in ((9.0, 5.0), (10.5, 6.5), (11.0, 7.3), (12.35, 6.5), (12.35, 7.3)):
    print('USB plug grip', w, 'x', h, 'overlap', {n: [V(plug(v[0], w, h, dx, dz).intersect(case)) for dx, dz in ((0, 0), (.15, .15), (-.15, -.15))] for n, v in C.USB.items()}, 'two together', V(plug(C.XS[0], w, h).intersect(plug(C.XS[1], w, h))))
jp = C.box(10.0, C.JST_Y - 3.5, C.ZT + 0.15, 30, C.JST_Y + 3.5, C.ZT + 2.95); print('motor plug 7.0 x 2.8', V(jp.intersect(case)))
for d in (0, .1): print('bolts off by', d, [max(V(C.bolt(x + a * d, y + b * d).intersect(case)) for a in (-1, 1) for b in (-1, 1)) for x, y in C.BOLTS])
for d in (0, .1): print('short bolts off by', d, [max(V(C.short(x + a * d, y + b * d).intersect(C.base)) for a in (-1, 1) for b in (-1, 1)) for x, y in C.SHORT])
for x, y in C.BOLTS + C.SHORT: print('open straight through the spacer at', (x, y), V(C.cyl(x, y, -0.5, 8, 1.75).intersect(C.base)) == 0)
b = C.board(); parts = {n: (C.shell((v['xy'][0] + v['xy'][2]) / 2, 0, v['xy'][1], v['xy'][3]) if n in C.USB else C.box(*v['xy'][:2], C.ZT, *v['xy'][2:], C.ZT + v['h'])) for n, v in C.REAL.items()}
gap = sorted((round(C.lid.val().distance(p.val()), 2), n) for n, p in parts.items()); print('smallest lid gaps to parts', gap[:8])
gp = sorted(round(C.lid.val().distance(C.box(q[0], q[1], C.ZT, q[2], q[3], C.ZT + 0.3).val()), 2) for q in C.PADS); print('smallest lid gap to a solder pad', gp[:4])
legs = [C.box(x - w / 2, y - h / 2, C.ZB - 1.0, x + w / 2, y + h / 2, C.ZB) for x, y, w, h in C.LEGS]; print('base to USB leg solder', min(round(C.base.val().distance(l.val()), 2) for l in legs))
top = C.lid.intersect(C.box(-30, -30, C.TOP - 0.5, 30, 30, C.TOP + 1)); print('bolt heads below the top', round(C.TOP - C.SEAT - C.HEAD_H, 2))
for t in (1.44, 1.6, 1.76):                          # JLCPCB: 1.6 mm +-10 %. The base stays, the lid sits on the board
    l = C.lid.translate((0, 0, t - 1.6)); print('board', t, 'lid-base overlap', V(l.intersect(C.base)), 'rim gap', round(C.ZB + t - C.WT, 2))
up = [V(C.lid.translate((0, 0, d)).intersect(C.base.union(C.board()))) + sum(V(C.lid.translate((0, 0, d)).intersect(p)) for p in parts.values()) for d in (0.5, 1, 2, 3, 4, 6, 8)]; print('lid coming down: touches', up)
full = C.board(); 
for p in parts.values(): full = full.union(p)
for x, y, w, h in C.LEGS: full = full.union(C.box(x - w / 2, y - h / 2, C.ZB - 1.0, x + w / 2, y + h / 2, C.ZB))
print('board dropping into the base: touches', [V(full.translate((0, 0, d)).intersect(C.base)) for d in (0, 0.5, 1, 2, 3)])
import math
for a in (45, 135, 225, 315):
    q = 0.02; ray = C.cq.Workplane('XY').box(12, q, 0.1, centered=(False, True, True)).translate((14, 0, C.ZB + 0.8)).rotate((0, 0, 0), (0, 0, 1), a)
    th = lambda s, dz=0: round(ray.translate((0, 0, dz)).intersect(s).val().Volume() / q / 0.1, 2)
    print('corner', a, 'base wall at the board tip', th(C.base), 'mm')
