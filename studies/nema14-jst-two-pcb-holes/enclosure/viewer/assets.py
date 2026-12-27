"""3D models for the viewer build (publish/enclosure.circuit.tsx): printed parts, short bolt and board as coloured GLB files, Z-up.
usage: assets.py board_from_gltf.glb publish/assets"""
import sys, os, json, numpy as np, trimesh, cadquery as cq
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/..'); import case as C
src, out = sys.argv[1:3]; TAG = '-v' + json.load(open(H + '/../../publish/package.json'))['version'].replace('.', '')      # new names per version, so no viewer shows an old model
def wglb(solid, name, rgb, metal=0.0):
    cq.exporters.export(solid, '/tmp/_a.stl', tolerance=0.01, angularTolerance=0.1); m = trimesh.load('/tmp/_a.stl'); m.merge_vertices(); m = trimesh.graph.smooth_shade(m, angle=0.5)
    lin = [int(round(255 * (((c / 255 + 0.055) / 1.055) ** 2.4))) for c in rgb]
    m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(baseColorFactor=[*lin, 255], metallicFactor=metal, roughnessFactor=0.6)); trimesh.Scene(m).export(f'{out}/{name}{TAG}.glb'); print(name, m.bounds.round(2).tolist())
BLACK = (21, 22, 25)                                   # #151619: the black in the shop's NEMA17 print project
wglb(C.base, 'nema14-jst-spacer', BLACK); wglb(C.lid, 'nema14-jst-lid', BLACK)
r = ((C.BH_D / 2) ** 2 + C.BH_H ** 2) / (2 * C.BH_H)                                                                      # ISO 7380-1 M3: domed head 5.7 x 1.65, 2.0 hex, 1.04 deep
head = cq.Workplane('XY').circle(C.BH_D / 2).extrude(C.BH_H).intersect(cq.Workplane('XY').sphere(r).translate((0, 0, C.BH_H - r))).cut(cq.Workplane('XY').workplane(offset=C.BH_H - 1.04).polygon(6, 2.0 / 0.8660254).extrude(2))
wglb(head.union(C.cyl(0, 0, -C.SHORT_L, 0.01, 1.5).faces('<Z').chamfer(0.3)), 'bolt-m3x25-iso7380', BLACK)
wglb(C.bolt(0, 0).translate((0, 0, -C.SEAT)).edges('>Z').fillet(0.3).cut(cq.Workplane('XY').workplane(offset=C.HEAD_H - 1.8).polygon(6, 2.5 / 0.8660254).extrude(2)), 'bolt-m3x35-din912', BLACK)      # Z = 0 under the head
def small(m):                                          # every corner once, no stored normals (viewers then shade flat): 11 MB -> 3 MB. The registry refuses big uploads
    if getattr(m.visual, 'uv', None) is not None and getattr(m.visual.material, 'baseColorTexture', None) is not None: return m
    v, i = np.unique(m.vertices.round(4), axis=0, return_inverse=True); f = i.reshape(-1)[m.faces]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    return trimesh.Trimesh(v, f, visual=trimesh.visual.TextureVisuals(material=m.visual.material), process=False)
def index16(g):                                       # triangle indexes as 16-bit numbers where they fit
    import struct
    n = struct.unpack('<I', g[12:16])[0]; j = json.loads(g[20:20 + n]); b = g[28 + n:]; use = {}; out = b''
    for a in j['accessors']: use.setdefault(a['bufferView'], []).append(a)
    for k, v in enumerate(j['bufferViews']):
        d = b[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]; A = use.get(k, [])
        if len(A) == 1 and A[0]['componentType'] == 5125 and not A[0].get('byteOffset'):
            q = np.frombuffer(d, '<u4')[:A[0]['count']]
            if q.max() < 65535: d = q.astype('<u2').tobytes(); A[0]['componentType'] = 5123
        v['byteOffset'], v['byteLength'] = len(out), len(d); out += d + bytes(-len(d) % 4)
    j['buffers'] = [{'byteLength': len(out)}]; h = json.dumps(j, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4)
    return struct.pack('<4sII', b'glTF', 2, 28 + len(h) + len(out)) + struct.pack('<I4s', len(h), b'JSON') + h + struct.pack('<I4s', len(out), b'BIN\0') + out
s = trimesh.load(src); s.apply_transform(np.array([[-1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)); flat = trimesh.Scene()   # Y-up, X mirrored -> board frame
for i, n in enumerate(sorted(s.graph.nodes_geometry)): T, g = s.graph[n]; m = s.geometry[g].copy(); m.apply_transform(T); flat.add_geometry(small(m), geom_name=f'p{i}', node_name=f'p{i}')   # one mesh per part: the Drawing tab drops shared meshes
assert abs(flat.bounds - s.bounds).max() < 1e-3 and len(flat.geometry) == len(s.graph.nodes_geometry); open(f'{out}/nema14-jst-pcba{TAG}.glb', 'wb').write(index16(trimesh.exchange.gltf.export_glb(flat, include_normals=False))); print('pcba', flat.bounds.round(2).tolist(), len(flat.geometry), 'meshes')
