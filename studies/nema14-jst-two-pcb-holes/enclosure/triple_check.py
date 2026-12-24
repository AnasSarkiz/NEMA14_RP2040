"""Second, independent overlap check. Uses the exported STL files (what gets printed) and the manufacturers' 3D meshes, not case.py's solids or boxes.
usage: python3 triple_check.py"""
import json, glob, os, re, numpy as np, trimesh, fcl
H = os.path.dirname(os.path.abspath(__file__)); c = json.load(open(H + '/board-v0.1.29.circuit.json')); R = '/home/claude/'
ZB, T = 4.4, 1.6; ZT = ZB + T
lid = trimesh.load(H + '/print/NEMA14-JST-v4-lid.stl'); base = trimesh.load(H + '/print/NEMA14-JST-v4-base.stl')
lid.apply_transform(trimesh.transformations.rotation_matrix(np.pi, (1, 0, 0))); lid.apply_translation((0, 0, 14.0 - lid.bounds[1][2]))
base.apply_translation((0, 0, -base.bounds[0][2]))
print('STL lid', lid.bounds.round(2).tolist(), lid.is_watertight, '| spacer', base.bounds.round(2).tolist(), base.is_watertight)
def cyl(x, y, z0, z1, r): m = trimesh.creation.cylinder(r, z1 - z0, sections=96); m.apply_translation((x, y, (z0 + z1) / 2)); return m
def box(x0, y0, z0, x1, y1, z1): m = trimesh.creation.box((x1 - x0, y1 - y0, z1 - z0)); m.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); return m
holes = [(e['x'], e['y'], e['hole_diameter']) for e in c if e['type'] == 'pcb_hole' and e['hole_diameter'] > 2]
def pcb(half=15.7, t=T): return trimesh.boolean.difference([box(-half, -half, ZB, half, half, ZB + t)] + [cyl(x, y, 0, 10, d / 2) for x, y, d in holes], engine='manifold')
S = {e['source_component_id']: e for e in c if e['type'] == 'source_component'}; cad = {e['pcb_component_id']: e for e in c if e['type'] == 'cad_component'}
files = {os.path.basename(f)[:-4]: f for f in sorted(glob.glob(R + 'NEMA14_RP2040*/imports/supplier/*/*.obj'))}
pads = {}
for e in c:
    if e['type'] in ('pcb_smtpad', 'pcb_plated_hole') and e.get('x') is not None: pads.setdefault(e['pcb_component_id'], []).append((e['x'], e['y'], e.get('width') or e.get('outer_width') or 0, e.get('height') or e.get('outer_height') or 0))
bodies = json.load(open(H + '/bodies.json')); parts = {}; boxed = []; off = []
for e in c:
    if e['type'] != 'pcb_component' or e['layer'] != 'top': continue
    s = S[e['source_component_id']]; n = s['name']; m = cad.get(e['pcb_component_id'], {}); mpn = re.sub(r'[^A-Za-z0-9]', '_', s.get('manufacturer_part_number') or '')
    f = files.get(mpn) or files.get('A_' + mpn)
    if not f: 
        if n in bodies: b = bodies[n]; parts[n] = box(*b['xy'][:2], ZT, *b['xy'][2:], ZT + b['h']); boxed.append(n)
        continue
    g = trimesh.load(f, force='mesh'); g.merge_vertices(); a = np.radians((m.get('rotation') or {}).get('z', 0)); g.apply_transform(trimesh.transformations.rotation_matrix(a, (0, 0, 1)))
    if n in ('J_PD', 'J_DATA'):                       # put the mesh's own shield legs into the board's real slots
        Q = [q for q in g.section((0, 0, 1), (0, 0, -0.4)).discrete if np.ptp(q, 0)[1] > 0.6]; mid = lambda v: (min(v) + max(v)) / 2
        L = [(p['x'], p['y']) for p in c if p['type'] == 'pcb_plated_hole' and p['pcb_component_id'] == e['pcb_component_id']]; C2 = [((q.min(0) + q.max(0)) / 2)[:2] for q in Q]
        d = np.array([mid([q[0] for q in L]) - mid([q[0] for q in C2]), mid([q[1] for q in L]) - mid([q[1] for q in C2])]); assert len(C2) == 4
        print(n, 'legs to slot centres, worst error', round(max(min(np.hypot(*(q + d - l)) for l in L) for q in C2), 3), 'mm; mouth at y', round(g.bounds[1][1] + d[1], 2))
        g.apply_translation((*d, ZT))
    else:
        P = pads[e['pcb_component_id']]; px = (min(p[0] - p[2] / 2 for p in P) + max(p[0] + p[2] / 2 for p in P)) / 2; py = (min(p[1] - p[3] / 2 for p in P) + max(p[1] + p[3] / 2 for p in P)) / 2
        o = {'x': 0, 'y': 0, **(m.get('model_origin_position') or {})}; w = m.get('position') or {'x': px, 'y': py}; ca, sa = np.cos(a), np.sin(a); x = w['x'] - (o['x'] * ca - o['y'] * sa); y = w['y'] - (o['x'] * sa + o['y'] * ca)
        g.apply_translation((x, y, ZT - g.bounds[0][2])); q = g.bounds.mean(0)
        if np.hypot(q[0] - px, q[1] - py) > 0.4: off.append((n, round(q[0] - px, 2), round(q[1] - py, 2)))
    parts[n] = g
print(len(parts), 'parts, real mesh:', len(parts) - len(boxed), '| box from the datasheet:', boxed); print('mesh centre away from its pads:', off)
def obj(m): b = fcl.BVHModel(); b.beginModel(len(m.vertices), len(m.faces)); b.addSubModel(m.vertices, m.faces); b.endModel(); return fcl.CollisionObject(b, fcl.Transform())
def gap(a, b): 
    if fcl.collide(a, b, fcl.CollisionRequest(), fcl.CollisionResult()): return 0.0
    return fcl.distance(a, b, fcl.DistanceRequest(), fcl.DistanceResult())
inside = lambda case, m: bool(case.contains(m.vertices[:: max(1, len(m.vertices) // 300)]).any())
vol = lambda a, b: round(abs(trimesh.boolean.intersection([a, b], engine='manifold').volume), 4)
OL, OB = obj(lid), obj(base)
if __name__ == '__main__':
    B = pcb(); print('\nPCB / lid overlap', vol(B, lid), 'mm3 | PCB / spacer overlap', vol(B, base), 'mm3 | lid / spacer', vol(lid, base), 'mm3')
    res = sorted((round(gap(obj(g), o), 2), n, k) for n, g in parts.items() for k, o in (('lid', OL), ('spacer', OB)))
    print('parts inside plastic:', [(n, k) for n, g in parts.items() for k, m in (('lid', lid), ('spacer', base)) if inside(m, g)]); print('closest parts:', res[:10])
    for dz in (0.25, 0.5, 1, 2, 3, 5, 8):
        l = lid.copy(); l.apply_translation((0, 0, dz)); o = obj(l); hit = [n for n, g in parts.items() if gap(obj(g), o) == 0]; b = B.copy(); b.apply_translation((0, 0, dz)); 
        up = []
        for n in ('J_PD', 'J_DATA'): g = parts[n].copy(); g.apply_translation((0, 0, dz)); up += [n] if gap(obj(g), OB) == 0 else []
        print('lid %.2f mm up: hits' % dz, hit, '| board %.2f mm up: overlap with spacer' % dz, vol(b, base), 'USB hits', up)
    for name, half, sh in (('nominal', 15.7, 0), ('board +0.2 mm wide', 15.8, 0), ('print 0.1 mm tight', 15.7, .1), ('both at once', 15.8, .1)):
        q = pcb(half + sh); q2 = trimesh.boolean.intersection([base, q], engine='manifold'); tip = 32.4 / 2**.5 - .56 - 0; print('%-20s side gap %.2f mm, corner gap %.2f mm, overlap %.3f mm3' % (name, 15.9 - half - sh, (31.4 + .15 * 2**.5 - 2 * half) / 2**.5 - sh, abs(q2.volume)))
