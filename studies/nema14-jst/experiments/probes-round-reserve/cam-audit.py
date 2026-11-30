from pathlib import Path
import json,re,collections,dataclasses,math,warnings
from gerbonara import GerberFile,ExcellonFile
from gerbonara.utils import MM
from gerbonara.graphic_objects import Flash
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-24';root=A/'CAM-DO-NOT-FABRICATE';before=json.load(open(R/'artifacts/iteration-21/candidate.circuit.json'));after=json.load(open(A/'candidate.circuit.json'));vs={**json.load(open(R/'experiments/probes-complete/vias.json')),'V_TP_BOOT':json.load(open(R/'experiments/probes-round-reserve/boot.json'))['via']}
def canonical(s):
 s=re.sub(r'^%TF\.CreationDate,.*?\*%\n|^G04 Created by tscircuit \(builder\) date .*?\*\n|^; DRILL file \{tscircuit\} date .*?\n|^; #@! TF\.CreationDate,.*?\n','',s,flags=re.M);defs=dict(re.findall(r'%ADD(\d+)([^%]+)\*%',s));s=re.sub(r'%ADD\d+[^%]+\*%\n?','',s);return re.sub(r'D(\d+)\*',lambda m:'AP['+defs[m[1]]+']*' if int(m[1])>=10 else m[0],s)
unchanged=[]
for name in ['B_Paste.gbr','F_Paste.gbr','B_SilkScreen.gbr','F_SilkScreen.gbr','Edge_Cuts.gbr','F_Fab.gbr','drill_npth.drl','B_Mask.gbr','F_Mask.gbr']:
 assert canonical((root/'before'/name).read_text())==canonical((root/'after'/name).read_text()),name;unchanged.append(name)
parsed={};warns=[]
for mode in ['before','after']:
 for name in ['B_Cu.gbr','F_Cu.gbr','B_Mask.gbr','F_Mask.gbr','B_Paste.gbr','F_Paste.gbr','drill-L1-L4.drl']:
  with warnings.catch_warnings(record=True) as ws:
   warnings.simplefilter('always');g=ExcellonFile.open(root/mode/name) if name.endswith('.drl') else GerberFile.open(root/mode/name)
  parsed[mode,name]=g;warns.extend({'file':mode+'/'+name,'warning':str(w.message)} for w in ws)
def primitives(o):return json.dumps([{'type':type(p).__name__,**dataclasses.asdict(p)} for p in o.to_primitives(MM)],sort_keys=True)
def at(g,x,y):
 # Excellon emitter rounds XY to four decimal mm (half-step0.00005).
 # Gerber is checked at its finer precision; no clearance rule changes.
 tol=.00005000001 if isinstance(g,ExcellonFile) else 1e-6
 return [o for o in g.objects if isinstance(o,Flash) and abs(o.x-x)<=tol and abs(o.y-y)<=tol]
def diameter(o):
 ps=list(o.to_primitives(MM));assert len(ps)==1 and type(ps[0]).__name__=='Circle';return 2*ps[0].r
via_rows=[]
for name,v in vs.items():
 row={'via':name,'center_mm':[v['x'],v['y']]}
 for file,want in [('B_Cu.gbr',.55),('F_Cu.gbr',.55),('drill-L1-L4.drl',.3)]:
  old=at(parsed['before',file],v['x'],v['y']);new=at(parsed['after',file],v['x'],v['y']);assert not old and len(new)==1 and abs(diameter(new[0])-want)<1e-6,(name,file,len(old),len(new));row[file]=diameter(new[0]);
  if file.endswith('.drl'):
   delta=math.dist([new[0].x,new[0].y],[v['x'],v['y']]);row['actual_drill_XY_mm']=[new[0].x,new[0].y];row['export_rounding_delta_mm']=delta;row['annular_margin_after_existing_process_budget_and_rounding_mm']=.01-delta;assert .01-delta>0
 vnative=next(e for e in after if e['type']=='pcb_via' and math.dist([e['x'],e['y']],[v['x'],v['y']])<1e-6);assert vnative.get('tented_on_top') is True and vnative.get('tented_on_bottom') is True;row['both_mask_apertures']=0;assert not at(parsed['after','B_Mask.gbr'],v['x'],v['y']) and not at(parsed['after','F_Mask.gbr'],v['x'],v['y']);via_rows.append(row)
# Actual mask old plots are an exact multiset subset; added eight are circles,
# so existing parser LR0/180 limitations cannot conceal a changed old mask plot.
for name in ['B_Mask.gbr','F_Mask.gbr','drill-L1-L4.drl']:
 old=collections.Counter(primitives(o) for o in parsed['before',name].objects);new=collections.Counter(primitives(o) for o in parsed['after',name].objects);assert not(old-new),name;expected=9 if name.endswith('.drl') else 0;assert sum((new-old).values())==expected,(name,sum((new-old).values()))
sc={e['source_component_id']:e['name'] for e in after if e['type']=='source_component'};pc={e['pcb_component_id']:sc.get(e['source_component_id']) for e in after if e['type']=='pcb_component'};probe_rows=[]
for p in [e for e in after if e['type']=='pcb_smtpad' and pc.get(e['pcb_component_id'],'').startswith('TP_')]:
 for file in ['B_Cu.gbr','B_Mask.gbr']:
  a=at(parsed['before',file],p['x'],p['y']);b=at(parsed['after',file],p['x'],p['y']);assert len(a)==len(b)==1 and primitives(a[0])==primitives(b[0]) and abs(diameter(b[0])-1.1)<1e-6
 assert not at(parsed['after','B_Paste.gbr'],p['x'],p['y']);probe_rows.append({'probe':pc[p['pcb_component_id']],'Cu_mask_diameter_mm':1.1,'paste_objects':0})
assert len(probe_rows)==7 and len(parsed['after','B_Paste.gbr'].objects)==8
report={'base_commit':'96793eb4a93fd594bc048e217970b4ad2986b2c6','all7probe_Cu_mask_and_paste_unchanged_in_actual_Gerber':probe_rows,'all_original_mask_shapes_retained':True,'both_mask_Gerber_graphics_exactly_unchanged':True,'new_via_mask_openings':0,'new_vias_native_intent_both_sides_tented':True,'pinned_exporter_caveat':'0.0.112 mask emitter handles pcb_smtpad/pcb_plated_hole but omits pcb_via regardless of tenting flags. This matches explicitly tented new vias; untented-via masks are not validated here.','new_native_vias_read_back_from_actual_Cu_mask_plated_drill_file':via_rows,'all_old_plated_drill_tool_shapes_positions_retained':True,'bottom_paste_objects_unchanged':8,'unchanged_actual_silk_paste_outline_and_NPTH_graphics':unchanged,'exporter':'circuit-json-to-gerber0.0.112','reader':'Gerbonara1.6.3','reader_warnings':warns,'reader_limitation':'RetainedLR0/180 interpretation warnings; old mask records/commands unchanged and all added masks/drills are rotation-invariant circles. No general CAM DRC or plating acceptance claim.','new_process':'Original0.30/0.55 ordinary through-vias outside existing SMT/body/probe reserves; no fill/cap/planarization assumed. Both-side solder-mask tenting declared for new vias; mask geometry unchanged. Tenting is not fill/cap and supplier acceptance remains unverified.','fabrication_ready':False};(A/'CAM-readback.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
