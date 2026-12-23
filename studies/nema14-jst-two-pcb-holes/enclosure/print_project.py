"""One-plate Bambu Studio project (.3mf) and one-plate STL of the fit-test parts: dummy board, lid, base, test pins. --pins makes a project with only the pins.
usage: python3 print_project.py BambuStudio/resources/profiles/BBL [thumbnail.png] [--pins]
Settings = Bambu's own system presets for the P2S, 0.6 mm nozzle. Only the keys in CHANGED (and LID, for the lid alone) differ from them."""
import json, os, sys, zipfile, numpy as np, trimesh
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'print/'); PROF = sys.argv[1]
PRINTER, PROCESS, FILAMENT = 'Bambu Lab P2S 0.6 nozzle', '0.18mm Balanced Quality @BBL P2S 0.6 nozzle', 'Bambu PLA Basic @BBL P2S 0.6 nozzle'
CHANGED = {'wall_loops': '3', 'wall_generator': 'arachne', 'elefant_foot_compensation': '0.15', 'outer_wall_speed': ['60', '60', '60']}   # last two: as in Bambu's 0.4 mm High Quality preset
LID = {'enable_support': '1', 'support_type': 'normal(auto)', 'support_on_build_plate_only': '1', 'support_remove_small_overhang': '0'}   # bolt-head seats in the 2 pockets
PINS = ('Test pins', 'v3-test-pins', 128.0, {}, 90.0)
PARTS = [('Dummy board', 'board-dummy', 84.0, {}), ('Lid', 'v3-lid', 128.0, LID), ('Base', 'v3-base', 172.0, {}), PINS]
OUT, STLOUT, TITLE = 'v3-fit-test-P2S-0.6mm.3mf', 'v3-fit-test-plate.stl', 'NEMA14 JST fit test v3'
if '--pins' in sys.argv: sys.argv.remove('--pins'); PARTS, OUT, STLOUT, TITLE = [('Test pins', 'v3-test-pins', 128.0, {})], 'test-pins-P2S-0.6mm.3mf', None, 'NEMA14 test pins'
VERSION = '02.03.00.70'                                              # first series with the P2S; newer apps read it without a warning
META = {'type', 'name', 'from', 'instantiation', 'setting_id', 'inherits', 'include', 'description', 'filament_id', 'compatible_printers', 'compatible_prints',
        'compatible_printers_condition', 'compatible_prints_condition', 'renamed_from', 'version', 'url',
        # in Bambu's profiles but not settings the app knows
        'deretract_speed_extruder_change', 'extruder_clearance_radius', 'extruder_height_gap', 'filament_contact_safe', 'filament_emission_safe', 'filament_ingredients_safe',
        'filament_long_retractions_when_ec', 'filament_retraction_distances_when_ec', 'layer_time_smoothing', 'layer_time_smoothing_threshold'}
def preset(kind, name):
    d = json.load(open(os.path.join(PROF, kind, name + '.json'))); out = preset(kind, d['inherits']) if d.get('inherits') else {}
    for i in d.get('include', []): out.update(preset(kind, i))
    out.update(d); return out
pr, ps, fl = preset('machine', PRINTER), preset('process', PROCESS), preset('filament', FILAMENT)
cfg = {k: v for d in (pr, ps, fl) for k, v in d.items() if k not in META}
for k in CHANGED: assert k in ps, k
cfg.update(CHANGED)
cfg.update({'from': 'project', 'name': 'project_settings', 'version': VERSION, 'printer_settings_id': PRINTER, 'print_settings_id': PROCESS, 'filament_settings_id': [FILAMENT],
            'filament_ids': [fl['filament_id']], 'filament_colour': ['#F2754E'], 'filament_self_index': ['1'] * len(cfg['filament_extruder_variant']), 'filament_map': ['1'],
            'curr_bed_type': 'Textured PEI Plate', 'different_settings_to_system': [';'.join(sorted(CHANGED)), '', ''], 'inherits_group': ['', '', '']})
res, items, ocfg, inst, asm, all_ = [], [], [], [], [], []
for n, (name, f, x, over, *y) in enumerate(PARTS):
    y = y[0] if y else 128.0
    m = trimesh.load(P + f'NEMA14-JST-{f}.stl'); m.merge_vertices(); assert m.is_watertight, f
    c = m.bounds.mean(0); m.apply_translation([-c[0], -c[1], -m.bounds[0][2]]); mid, oid = 2 * n + 1, 2 * n + 2
    w = m.copy(); w.apply_translation([x, y, 0]); all_.append(w)
    v = ''.join(f'<vertex x="{a:.6f}" y="{b:.6f}" z="{z:.6f}"/>\n' for a, b, z in m.vertices); t = ''.join(f'<triangle v1="{a}" v2="{b}" v3="{q}"/>\n' for a, b, q in m.faces)
    res.append(f'<object id="{mid}" type="model"><mesh><vertices>\n{v}</vertices><triangles>\n{t}</triangles></mesh></object>\n<object id="{oid}" type="model"><components><component objectid="{mid}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/></components></object>\n')
    items.append(f'<item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0"/>\n')
    kv = lambda k, q: f'<metadata key="{k}" value="{q}"/>\n'
    ocfg.append(f'<object id="{oid}">\n{kv("name", name)}{kv("extruder", 1)}{"".join(kv(*o) for o in over.items())}<part id="{mid}" subtype="normal_part">\n{kv("name", name)}{kv("matrix", "1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1")}</part>\n</object>\n')
    inst.append(f'<model_instance>\n{kv("object_id", oid)}{kv("instance_id", 0)}{kv("identify_id", 100 + n)}</model_instance>\n')
X = '<?xml version="1.0" encoding="UTF-8"?>\n'; thumb = sys.argv[2] if len(sys.argv) > 2 else None
model = X + ('<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">\n'
    f'<metadata name="Application">BambuStudio-{VERSION}</metadata>\n<metadata name="BambuStudio:3mfVersion">1</metadata>\n<metadata name="Title">{TITLE}</metadata>\n<resources>\n') + ''.join(res) + '</resources>\n<build>\n' + ''.join(items) + '</build>\n</model>\n'
plate = '<plate>\n' + kv('plater_id', 1) + kv('plater_name', 'Fit test') + kv('locked', 'false') + (kv('thumbnail_file', 'Metadata/plate_1.png') if thumb else '') + ''.join(inst) + '</plate>\n'
rel = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n<Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
if thumb: rel += '<Relationship Target="/Metadata/plate_1.png" Id="rel-2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail"/>\n'
out = P + 'NEMA14-JST-' + OUT
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', X + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n<Default Extension="png" ContentType="image/png"/>\n</Types>\n')
    z.writestr('_rels/.rels', X + rel + '</Relationships>\n'); z.writestr('3D/3dmodel.model', model)
    z.writestr('Metadata/project_settings.config', json.dumps(cfg, indent=4, sort_keys=True)); z.writestr('Metadata/model_settings.config', X + '<config>\n' + ''.join(ocfg) + plate + '</config>\n')
    if thumb: z.write(thumb, 'Metadata/plate_1.png')
one = trimesh.util.concatenate(all_); STLOUT and one.export(P + 'NEMA14-JST-' + STLOUT)
print('plate size', one.extents.round(2), 'x', one.bounds[:, 0].round(1), 'y', one.bounds[:, 1].round(1), 'z', one.bounds[:, 2].round(2), 'config keys', len(cfg))
for a, b in ((0, 1), (1, 2)) if len(all_) > 2 else (): print('gap', round(all_[b].bounds[0][0] - all_[a].bounds[1][0], 1), 'mm')
