"""Printable stand-in for the board: outline, thickness, 2 holes, and solid blocks for the motor JST, both USB-Cs and the capacitor. usage: python3 dummy.py"""
import os, case as C, cadquery as cq, trimesh
b = C.board(0, 1.6, 4.5)
for n in ('J_MOTOR', 'J_PD', 'J_DATA', 'C_BULK'):
    x0, y0, x1, y1 = C.REAL[n]['xy']; h = C.REAL[n]['h']
    if n in C.USB: b = b.union(C.shell((x0 + x1) / 2, 0, y0, y1).translate((0, 0, 1.6 - C.ZT))).union(C.box(x0 + 1, y0, 1.5, x1 - 1, C.PCB_H, 3.1))
    elif n == 'C_BULK': b = b.union(C.box(x0, y0, 1.5, x1, y1, 2.8)).union(C.cyl((x0 + x1) / 2, (y0 + y1) / 2, 1.5, 1.6 + h, 2.5))
    else: b = b.union(C.box(x0, y0, 1.5, x1, y1, 1.6 + h))
b = b.cut(C.box(-20, C.PCB_H, 0.5, 20, 20, 1.8))
if __name__ == '__main__':
    p = C.HERE + '/print/NEMA14-JST-board-dummy'; cq.exporters.export(b, p + '.stl', tolerance=0.01, angularTolerance=0.1); cq.exporters.export(b, p + '.step')
    m = trimesh.load(p + '.stl'); q = b.translate((0, 0, C.ZB)); print('dummy', b.solids().size(), m.is_watertight, m.extents.round(2), 'overlap lid/base', C.vol(C.lid.intersect(q)), C.vol(C.base.intersect(q)))
