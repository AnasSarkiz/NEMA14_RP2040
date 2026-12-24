"""Smooth stand-ins for the 4 bolts, to line up case, board and motor before the real bolts arrive: 2 long (lid + board + spacer + motor), 2 short
(spacer + motor). No thread: they hold nothing. 2.9 mm shank, heads like M3 socket (long) and M3 button (short), one side flat so they print lying down.   usage: python3 pins.py"""
import case as C, cadquery as cq, trimesh
D, FLAT = 2.9, 1.15
def pin(n, h=C.HEAD_H, d=C.HEAD_D):
    p = C.cyl(0, 0, -n, 0.01, D / 2).faces('<Z').chamfer(0.5).union(C.cyl(0, 0, 0, h, d / 2)).cut(C.box(-5, -5, -60, -FLAT, 5, 60))
    p = p.translate((FLAT, 0, 0)).rotate((0, 0, 0), (0, 1, 0), -90); b = p.val().BoundingBox(); return p.translate((-b.xmin, 0, -b.zmin))
s = pin(30).union(pin(30).translate((0, 8, 0))).union(pin(20, C.BH_H, C.BH_D).translate((0, 16, 0))).union(pin(20, C.BH_H, C.BH_D).translate((0, 24, 0)))
if __name__ == '__main__':
    P = C.HERE + '/print/NEMA14-JST-v4-test-pins'; cq.exporters.export(s, P + '.stl', tolerance=0.01, angularTolerance=0.1); cq.exporters.export(s, P + '.step')
    m = trimesh.load(P + '.stl'); print('pins', m.body_count, m.is_watertight, m.extents.round(2), 'reach into motor: long', round(30 - C.SEAT, 1), 'short', 20 - C.SEAT2)
