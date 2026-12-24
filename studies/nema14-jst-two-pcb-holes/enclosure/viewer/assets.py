"""3D models for the viewer build (publish/enclosure.circuit.tsx): printed parts, short bolt and board as coloured GLB files, Z-up.
usage: assets.py board_from_gltf.glb publish/assets"""
import sys, os, json, numpy as np, trimesh, cadquery as cq
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/..'); import case as C
src, out = sys.argv[1:3]; TAG = '-v' + json.load(open(H + '/../../publish/package.json'))['version'].replace('.', '')      # new names per version, so no viewer shows an old model
def wglb(solid, name, rgb, metal=0.0):
    cq.exporters.export(solid, '/tmp/_a.stl', tolerance=0.01, angularTolerance=0.1); m = trimesh.load('/tmp/_a.stl'); m.merge_vertices(); m = trimesh.graph.smooth_shade(m, angle=0.5)
    lin = [int(round(255 * (((c / 255 + 0.055) / 1.055) ** 2.4))) for c in rgb]
    m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(baseColorFactor=[*lin, 255], metallicFactor=metal, roughnessFactor=0.6)); trimesh.Scene(m).export(f'{out}/{name}{TAG}.glb'); print(name, m.bounds.round(2).tolist())
wglb(C.base, 'nema14-jst-spacer', (43, 46, 51)); wglb(C.lid, 'nema14-jst-lid', (238, 106, 47))
r = ((C.BH_D / 2) ** 2 + C.BH_H ** 2) / (2 * C.BH_H)                                                                      # ISO 7380-1 M3: domed head 5.7 x 1.65, 2.0 hex, 1.04 deep
head = cq.Workplane('XY').circle(C.BH_D / 2).extrude(C.BH_H).intersect(cq.Workplane('XY').sphere(r).translate((0, 0, C.BH_H - r))).cut(cq.Workplane('XY').workplane(offset=C.BH_H - 1.04).polygon(6, 2.0 / 0.8660254).extrude(2))
wglb(head.union(C.cyl(0, 0, -C.SHORT_L, 0.01, 1.5).faces('<Z').chamfer(0.3)), 'bolt-m3x25-iso7380', (150, 153, 158), 0.3)
s = trimesh.load(src); s.apply_transform(np.array([[-1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)); flat = trimesh.Scene()   # Y-up, X mirrored -> board frame
for i, n in enumerate(sorted(s.graph.nodes_geometry)): T, g = s.graph[n]; m = s.geometry[g].copy(); m.apply_transform(T); flat.add_geometry(m, geom_name=f'p{i}', node_name=f'p{i}')   # one mesh per part: the Drawing tab drops shared meshes
assert abs(flat.bounds - s.bounds).max() < 1e-6 and len(flat.geometry) == len(s.graph.nodes_geometry); flat.export(f'{out}/nema14-jst-pcba{TAG}.glb'); print('pcba', flat.bounds.round(2).tolist(), len(flat.geometry), 'meshes')
