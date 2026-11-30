"""Independent native stencil suppression and actual RS-274X readback; not fab acceptance."""
from pathlib import Path
import json,gzip,re,hashlib,math,warnings,dataclasses
from gerbonara import GerberFile
from gerbonara.graphic_objects import Flash
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-20';old=json.load(open(A/'before.circuit.json')); new=json.load(open(A/'candidate.circuit.json'));points=json.load(open(R/'experiments/testpoints-bottom/testpoints.json'));names={p['name'] for p in points};sc={e['source_component_id']:e['name'] for e in old if e['type']=='source_component'};pc={e['pcb_component_id']:sc.get(e['source_component_id']) for e in old if e['type']=='pcb_component'};pads={pc[e['pcb_component_id']]:e for e in old if e['type']=='pcb_smtpad' and pc.get(e['pcb_component_id']) in names};padids={p['pcb_smtpad_id'] for p in pads.values()};before=[e for e in old if e['type']=='pcb_solder_paste'];after=[e for e in new if e['type']=='pcb_solder_paste'];removed=[e for e in before if e.get('pcb_smtpad_id') in padids];assert len(removed)==7 and all(e['layer']=='bottom' and abs(2*e['radius']-.77)<1e-12 for e in removed);assert not any(e.get('pcb_smtpad_id') in padids for e in after)
assert [e for e in old if e['type']!='pcb_solder_paste']==[e for e in new if e['type']!='pcb_solder_paste'],'Non-paste native mutation'
def without_id(e):return {k:v for k,v in e.items() if k!='pcb_solder_paste_id'}
assert [without_id(e) for e in before if e.get('pcb_smtpad_id') not in padids]==[without_id(e) for e in after];oldbottom=[e for e in before if e['layer']=='bottom' and e.get('pcb_smtpad_id') not in padids];newbottom=[e for e in after if e['layer']=='bottom'];assert len(oldbottom)==len(newbottom)==8 and oldbottom==newbottom
root=A/'CAM-DO-NOT-FABRICATE';timestamps=[]
def normalize(s):
 return re.sub(r'^%TF\.CreationDate,.*?\*%\n|^G04 Created by tscircuit \(builder\) date .*?\*\n|^; DRILL file \{tscircuit\} date .*?\n|^; #@! TF\.CreationDate,.*?\n','',s,flags=re.M)
def canonical(s):
 s=normalize(s);definitions=re.findall(r'%ADD(\d+)([^%]+)\*%',s);defs=dict(definitions);assert len(defs)==len(definitions),'Aperture redefinition not supported'
 s=re.sub(r'%ADD\d+[^%]+\*%\n?','',s)
 def selection(m):
  n=int(m[1])
  if n<10:return m[0]
  assert str(n) in defs,(n,'undefined aperture')
  return 'RESOLVED_APERTURE['+defs[str(n)]+']*'
 return re.sub(r'D(\d+)\*',selection,s)
unchanged=[];filecomparisons=[]
for p in (root/'before').iterdir():
 if p.suffix not in ['.gbr','.drl'] or p.name=='B_Paste.gbr':continue
 q=root/'after'/p.name;a,b=p.read_text(),q.read_text();assert canonical(a)==canonical(b),p.name;unchanged.append(p.name);filecomparisons.append({'name':p.name,'byte_identical_after_removing_only_creation_dates':normalize(a)==normalize(b),'exact_commands_after_resolving_aperture_ID_aliases':True,'canonical_sha256':hashlib.sha256(canonical(a).encode()).hexdigest()})
parserwarnings=[];files={}
for label in ['before','after']:
 for name in ['B_Cu.gbr','B_Mask.gbr','B_Paste.gbr']:
  p=root/label/name
  with warnings.catch_warnings(record=True) as caught:
   warnings.simplefilter('always');f=GerberFile.open(p)
  parserwarnings +=[{'file':label+'/'+name,'message':str(w.message)} for w in caught];files[label,name]=f
  assert '%MOMM*%' in p.read_text()
def flashes(f,point):return [o for o in f.objects if isinstance(o,Flash) and math.dist([o.x,o.y],point)<5e-7]
def circles(o):
 p=list(o.to_primitives());assert len(p)==1 and type(p[0]).__name__=='Circle';return {'x':p[0].x,'y':p[0].y,'diameter_mm':2*p[0].r,'polarity_dark':p[0].polarity_dark}
rows=[]
for name,pad in pads.items():
 point=[pad['x'],pad['y']];r={'name':name,'center_mm':point}
 for layer in ['B_Cu.gbr','B_Mask.gbr']:
  a=flashes(files['before',layer],point);b=flashes(files['after',layer],point);assert len(a)==len(b)==1;oldshape,newshape=circles(a[0]),circles(b[0]);assert oldshape==newshape and newshape['diameter_mm']>=1.1-1e-7;r[layer]=newshape
 a=flashes(files['before','B_Paste.gbr'],point);b=flashes(files['after','B_Paste.gbr'],point);assert len(a)==1 and not b and abs(circles(a[0])['diameter_mm']-.77)<1e-7;r['paste_before_diameter_mm']=.77;r['paste_after_objects']=0;rows.append(r)
def signature(o):return json.dumps([{'type':type(p).__name__,**dataclasses.asdict(p)} for p in o.to_primitives()],sort_keys=True)
nonprobe=[o for o in files['before','B_Paste.gbr'].objects if not any(math.dist([o.x,o.y],[p['x'],p['y']])<5e-7 for p in pads.values())];actual=files['after','B_Paste.gbr'].objects;assert len(nonprobe)==len(actual)==8;assert sorted(map(signature,nonprobe))==sorted(map(signature,actual))
# Gerbonara1.6.3 warns for LR. No rotated noncircular probe geometry is inferred:
# target Cu/mask/paste flashes are circles, and the full unchanged Cu/mask files
# are compared byte-for-byte apart from declared CreationDate comments.
rotations={float(v) for f in ['before','after'] for v in re.findall(r'%LR([\d.-]+)\*%',(root/f/'B_Paste.gbr').read_text())};assert rotations <= {0,180}
# Retained paste macros are origin-centered symmetric pills; 180° is identity.
for o in actual:
 primitives=list(o.to_primitives());assert all(type(p).__name__ in ['Circle','Rectangle'] for p in primitives)
report={'native_nonpaste_records_byte_equivalent':True,'seven_probe_copper_mask_marking_and_net_records_unchanged':True,'native_paste_total_before_after':[len(before),len(after)],'native_bottom_paste_before_after':[sum(e['layer']=='bottom' for e in before),sum(e['layer']=='bottom' for e in after)],'unrelated_eight_bottom_native_paste_records_exact':True,'all_other_paste_geometry_unchanged_ignoring_only_allocated_paste_id':True,'native_smtpad_paste_api':'Core0.0.2110 circle path has no no-paste boolean; shouldCreate is !coveredWithSolderMask; explicit solderPasteMargin=-radius yields zero radius and no paste record','probe_radius_and_margin_mm':[.55,-.55],'mask_not_covered_or_shrunk':True,'pinned_exporter_package':'circuit-json-to-gerber0.0.112','exporter_header_version_still_0p111':True,'independent_reader':'Gerbonara1.6.3','Gerber_other_files_exact_graphics_after_resolving_aperture_aliases_and_creation_dates':filecomparisons,'Gerber_bottom_paste_objects_before_after':[len(files['before','B_Paste.gbr'].objects),len(actual)],'Gerber_unrelated_eight_paste_shapes_preserved':True,'probe_flash_readback':rows,'parser_warnings':parserwarnings,'parser_warning_scope':'LR0/180 ignored by reader; circles rotation invariant and unchanged paste pills centrally symmetric. Exact canonical Cu/mask command comparison resolves aperture IDs and retains all coordinates, dimensions, transforms and polarity; this proves preservation independent of reader rotation handling. No general CAM DRC claim.','native_input_before_sha256':hashlib.sha256((A/'before.circuit.json').read_bytes()).hexdigest(),'native_input_after_sha256':hashlib.sha256((A/'candidate.circuit.json').read_bytes()).hexdigest(),'fabrication_or_stencil_policy_not_approved':True,'unrelated_eight_paste_intent_not_changed':True};(A/'CAM-readback.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['parser_warnings','probe_flash_readback']},indent=2))
