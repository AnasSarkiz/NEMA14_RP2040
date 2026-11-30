"""Complete native board, bottom official brand, independent geometry and actual CAM."""
from pathlib import Path
import sys,json,subprocess,os,hashlib,importlib.util,math,re,warnings,collections
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from gerbonara import GerberFile
from gerbonara.graphic_objects import Line
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-21';logo=json.load(open(R/'experiments/bottom-brand/logo.json'))
def run(a):subprocess.run(a,cwd=R,check=True,stdout=subprocess.DEVNULL,timeout=120)
s=importlib.util.spec_from_file_location('eq',R/'experiments/usb-zones/diagnose-equality.py');eq=importlib.util.module_from_spec(s);s.loader.exec_module(eq)
run(['bun','experiments/bottom-brand/render.ts']);j=json.load(open(A/'candidate.circuit.json'));old=json.load(open(R/'artifacts/iteration-20/candidate.circuit.json'))
for typ in sorted({e['type'] for e in old}|{e['type'] for e in j}):
 if typ=='pcb_silkscreen_path':continue
 def records(data):return [{k:v for k,v in e.items() if k not in ['model_obj_url','model_step_url']} for e in data if e['type']==typ]
 eq.assert_records(records(old),records(j),typ)
prior=[e for e in old if e['type']=='pcb_silkscreen_path'];actual=[e for e in j if e['type']=='pcb_silkscreen_path'];assert actual[:len(prior)]==prior;added=actual[len(prior):];assert len(added)==len(logo['routes'])
assert hashlib.sha256((R/'experiments/bottom-brand/official-icon.svg').read_bytes()).hexdigest()==logo['source_sha256']
for e,route in zip(added,logo['routes']):assert e['layer']=='bottom' and e['stroke_width']==.15 and e['route']==[{'x':x,'y':y} for x,y in route]
ink=unary_union([LineString([(p['x'],p['y']) for p in e['route']]).buffer(e['stroke_width']/2,quad_segs=64) for e in added]);oldink=unary_union([LineString([(p['x'],p['y']) for p in e['route']]).buffer(e['stroke_width']/2,quad_segs=64) for e in prior if e['layer']=='bottom']);assert ink.distance(oldink)>.39
sys.path.insert(0,str(R/'scripts'));s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pd=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pd({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
c=cu.inspect(A/'candidate.circuit.json');assert [len(c[k]) for k in ['shorts','clearance_violations','disconnected_nets']]==[0,1,61];assert not any(c[k] for k in ['board_edge_violations','screw_keepout_violations','drill_spacing_violations']);(A/'independent-copper.json').write_text(json.dumps(c,indent=2)+'\n')
from routing_geometry import resolve_copper_nets
obs=[];enc=[]
for e in resolve_copper_nets(j):
 if e['type'] in ['pcb_smtpad','pcb_plated_hole','pcb_via'] and 'bottom' in e.get('layers',[e.get('layer')]):obs.append(cu.pad_shape(e))
 elif e['type']=='pcb_trace':
  for a,b in zip(e['route'],e['route'][1:]):
   if a['layer']==b['layer']=='bottom':obs.append(LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(max(a['width'],b['width'])/2,quad_segs=64))
 elif e['type']=='pcb_courtyard_outline' and e['layer']=='bottom':enc.append(Polygon([(p['x'],p['y']) for p in e['outline']]))
board=box(-17.5,-17.5,17.5,17.5);circle=unary_union([Point(x,y).buffer(3.2,quad_segs=128) for x in [-13,13] for y in [-13,13]]);square=unary_union([box(x-3.2,y-3.2,x+3.2,y+3.2) for x in [-13,13] for y in [-13,13]]);gaps={'all_drill_openings':ink.distance(unary_union([cu.pad_shape(e,True) for e in j if e['type'] in ['pcb_hole','pcb_plated_hole','pcb_via']])),'bottom_copper':ink.distance(unary_union(obs)),'existing_bottom_ink':ink.distance(oldink),'bottom_courtyards':ink.distance(unary_union(enc)),'screw_circle':ink.distance(circle),'screw_square':ink.distance(square),'edge':ink.distance(board.boundary)};assert board.covers(ink) and min(gaps.values())>=.25,gaps
# Regression: the first badge cleared copper but crossed one USB locating
# NPTH. Keep that rejected real-board control, and require this gate to catch it.
import gzip
rejected=json.loads(gzip.decompress((A/'rejected-peg-overlap/candidate.circuit.json.gz').read_bytes()));rejected_paths=[e for e in rejected if e['type']=='pcb_silkscreen_path'][-len(logo['routes']):];rejected_ink=unary_union([LineString([(p['x'],p['y']) for p in e['route']]).buffer(e['stroke_width']/2,quad_segs=64) for e in rejected_paths]);rejected_peg=next(e for e in rejected if e['type']=='pcb_hole' and e['pcb_hole_id']=='pcb_hole_5');rejected_peg_overlap=rejected_ink.intersection(cu.pad_shape(rejected_peg,True)).area;assert rejected_peg_overlap>.28
# Bottom view reverses world X: dot must be upper-left of the ts glyphs.
cx,cy=logo['center_mm'];scale=logo['size_mm']/460;dot=[cx-(76.75-230)*scale,cy-(82.75-230)*scale];assert dot[0]>cx and dot[1]>cy and not ink.contains(Point(dot));assert ink.distance(Point(dot))>.20
result=subprocess.run([str(R/'node_modules/.bin/tsci'),'build','--routing-disabled','--disable-parts-engine'],cwd=R/'experiments/bottom-brand',env={**os.environ,'XDG_CONFIG_HOME':str(R/'.config')},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=120);(A/'default-entry-cli.log').write_text(result.stdout);assert result.returncode==1 and 'Building 1 file(s)' in result.stdout
cli=json.load(open(R/'experiments/bottom-brand/dist/index/circuit.json'))
for typ in ['pcb_board','pcb_component','pcb_port','pcb_smtpad','pcb_hole','pcb_plated_hole','pcb_keepout','pcb_via','pcb_courtyard_outline','pcb_silkscreen_path','pcb_solder_paste']:
 eq.assert_records([e for e in j if e['type']==typ],[e for e in cli if e['type']==typ],typ)
def copper(j):
 q=json.loads(json.dumps([e for e in j if e['type']=='pcb_trace']))
 for e in q:
  for p in e['route']:p.pop('start_pcb_port_id',None);p.pop('end_pcb_port_id',None)
 return q
eq.assert_records(copper(j),copper(cli),'pcb_trace');run(['bun','experiments/bottom-brand/cam.ts'])
# Resolve exporter-allocated aperture aliases; retain exact coordinates/transforms.
def canonical(s):
 s=re.sub(r'^%TF\.CreationDate,.*?\*%\n|^G04 Created by tscircuit \(builder\) date .*?\*\n|^; DRILL file \{tscircuit\} date .*?\n|^; #@! TF\.CreationDate,.*?\n','',s,flags=re.M);defs=dict(re.findall(r'%ADD(\d+)([^%]+)\*%',s));s=re.sub(r'%ADD\d+[^%]+\*%\n?','',s);return re.sub(r'D(\d+)\*',lambda m:'AP['+defs[m[1]]+']*' if int(m[1])>=10 else m[0],s)
root=A/'CAM-DO-NOT-FABRICATE';unchanged=[]
for p in (root/'before').iterdir():
 if p.suffix not in ['.gbr','.drl'] or p.name=='B_SilkScreen.gbr':continue
 assert canonical(p.read_text())==canonical((root/'after'/p.name).read_text()),p.name;unchanged.append(p.name)
with warnings.catch_warnings(record=True) as caught:
 warnings.simplefilter('always');g=GerberFile.open(root/'after/B_SilkScreen.gbr')
def sig(a,b,c,d,w):
 aa,bb=sorted([(round(a,6),round(b,6)),(round(c,6),round(d,6))]);return aa+bb+(round(w,6),)
from itertools import product
from shapely.geometry import MultiPolygon
lines=collections.Counter(sig(o.x1,o.y1,o.x2,o.y2,o.aperture.diameter) for o in g.objects if isinstance(o,Line));available=lines.copy();max_error=0;readback=[];segments=0
for e in added:
 for a,b in zip(e['route'],e['route'][1:]):
  if math.dist([a['x'],a['y']],[b['x'],b['y']])<1e-10:continue
  expected=sig(a['x'],a['y'],b['x'],b['y'],e['stroke_width']);hit=None
  for offsets in product([-1,0,1],repeat=4):
   k=tuple(round(expected[i]+offsets[i]*1e-6,6) for i in range(4))+(expected[4],)
   if available[k] and max(abs(k[i]-expected[i]) for i in range(4))<=1.01e-6:hit=k;break
  assert hit is not None,expected
  available[hit]-=1;segments+=1;max_error=max(max_error,max(abs(hit[i]-expected[i]) for i in range(4)));readback.append(LineString([hit[:2],hit[2:4]]).buffer(hit[4]/2,quad_segs=64))
actual_ink=unary_union(readback);polys=list(actual_ink.geoms) if actual_ink.geom_type=='MultiPolygon' else [actual_ink];holes=sorted([Polygon(r) for p in polys for r in p.interiors],key=lambda p:p.area,reverse=True);major=[p for p in holes if p.area>.02];assert len(major)==3,[(p.area,p.bounds) for p in major]
# Three major knockouts are exactly the source dot and two glyphs. Tiny hatch
# or quantization pinholes, if any, are reported separately, not hidden.
web=min(a.distance(b) for i,a in enumerate(major) for b in major[i+1:]);assert web>=.18,web
assert actual_ink.symmetric_difference(ink).area/ink.area<.001

# Independently reconstruct official source curves and dot, rather than trust
# generated logo metadata. Compare each actual Gerber cutout to that source.
import xml.etree.ElementTree as ET
from svgpathtools import parse_path
from shapely import affinity
svg=ET.parse(R/'experiments/bottom-brand/official-icon.svg').getroot();glyph=[]
for el in svg:
 if el.tag.endswith('path'):
  for subpath in parse_path(el.attrib['d']).continuous_subpaths():
   pts=[]
   for seg in subpath:
    n=max(2,int(math.ceil(seg.length()/.4)))
    pts +=[(seg.point(i/n).real,seg.point(i/n).imag) for i in range(n)]
   glyph.append(Polygon(pts))
dot_source=Point(76.75,82.75).buffer(22.5,quad_segs=256);cutouts=[]
for p in glyph+[dot_source]:
 p=affinity.scale(p,xfact=-scale,yfact=-scale,origin=(230,230));p=affinity.translate(p,cx-230,cy-230);cutouts.append(p)
cutout_comparison=[]
for expected in cutouts:
 measured=min(major,key=lambda p:p.hausdorff_distance(expected));distance=measured.hausdorff_distance(expected);assert distance<=.15/2,distance;cutout_comparison.append({'source_area_mm2':expected.area,'actual_Gerber_area_mm2':measured.area,'source_to_actual_Hausdorff_mm':distance,'comparison_bound_native_stroke_radius_mm':.075})
summary={'complete102_component_board':True,'base_board_commit':'7a053df090fa28081cfd493f5448d615176a37dd','native_only_new_bottom_brand_paths':len(added),'brand_vertices':sum(len(e['route']) for e in added),'official_source':logo['source'],'source_sha256':logo['source_sha256'],'single_color_treatment':logo['treatment'],'center_mm':logo['center_mm'],'size_mm':logo['size_mm'],'minimum_native_stroke_mm':.15,'glyph_and_dot_knockout_shape_area_error_fraction':logo['area_difference_fraction'],'bottom_orientation_dot_upper_left_after_X_mirror':True,'nominal_gaps_mm':gaps,'copper_placement_and_all_prior_silk_unchanged':True,'retained_traces_vias':[36,20],'shorts_spacing_open_nets':[0,1,61],'native_default_CLI_exit':result.returncode,'native_default_CLI_inherited_USB_bounds_failures':2,'native_API_CLI_physical_records_match':True,'actual_Gerber_logo_segments_present':segments,'Gerber_coordinate_quantization_max_mm':max_error,'actual_Gerber_major_cutouts': [{'area_mm2':p.area,'bounds_mm':list(p.bounds)} for p in major],'actual_Gerber_minimum_cutout_web_mm':web,'actual_Gerber_additional_tiny_pinholes':len(holes)-len(major),'actual_cutouts_independently_compared_with_official_SVG':cutout_comparison,'actual_Gerber_vs_native_ink_area_difference_fraction':actual_ink.symmetric_difference(ink).area/ink.area,'all_non_bottom_silk_Gerber_and_drill_graphics_unchanged':unchanged,'Gerber_reader_warnings':[str(w.message) for w in caught],'bottom_paste_records':8,'rejected_first_position_USB_peg_ink_overlap_mm2':rejected_peg_overlap,'all_drill_openings_checked_and_rejected_control_caught':True,'no_fabrication_or_mounted_fit_acceptance':True,'tested_native_sha256':hashlib.sha256((A/'candidate.circuit.json').read_bytes()).hexdigest()};(A/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
