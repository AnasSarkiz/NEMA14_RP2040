import sys,json,copy; sys.path.insert(0,'/home/claude/scripts')
from geom import *
def swap(d,target='R_PG',donor='R_REF_L'):
  src,pc,cid,sp,pp,net=maps(d)
  tid,did=cid[target],cid[donor]
  tc=[e for e in d if e['type']=='pcb_component' and e['pcb_component_id']==tid][0]
  dc=[e for e in d if e['type']=='pcb_component' and e['pcb_component_id']==did][0]
  dx,dy=tc['center']['x']-dc['center']['x'],tc['center']['y']-dc['center']['y']
  tports={sp[e['source_port_id']]['name']:e for e in d if e['type']=='pcb_port' and e['pcb_component_id']==tid}
  dports={e['pcb_port_id']:sp[e['source_port_id']]['name'] for e in d if e['type']=='pcb_port' and e['pcb_component_id']==did}
  kinds=('pcb_smtpad','pcb_solder_paste','pcb_fabrication_note_path','pcb_fabrication_note_text','pcb_courtyard_outline','pcb_silkscreen_path','pcb_silkscreen_text')
  d=[e for e in d if not(e.get('pcb_component_id')==tid and e['type'] in kinds)]
  new=[];n=0
  for e in list(d):
    if e.get('pcb_component_id')==did and e['type'] in kinds:
      c=copy.deepcopy(e); n+=1; c['pcb_component_id']=tid
      for k in list(c):
        if k.endswith('_id') and k.startswith(('pcb_smtpad','pcb_solder_paste','pcb_fabrication','pcb_courtyard','pcb_silkscreen')): c[k]=f"{c[k]}_rpg0402_{n}"
      if 'pcb_port_id' in c: c['pcb_port_id']=tports[dports[c['pcb_port_id']]]['pcb_port_id']
      if 'pcb_smtpad_id' in c and c['type']=='pcb_solder_paste': c['pcb_smtpad_id']=c['pcb_smtpad_id']
      if 'x' in c and isinstance(c['x'],(int,float)): c['x']+=dx; c['y']+=dy
      for k in ('anchor_position','center'):
        if isinstance(c.get(k),dict): c[k]['x']+=dx; c[k]['y']+=dy
      for k in ('route','points','outline'):
        if isinstance(c.get(k),list):
          for p in c[k]:
            if isinstance(p,dict) and 'x' in p: p['x']+=dx; p['y']+=dy
      if c['type']=='pcb_fabrication_note_text' and 'text' in c: c['text']=c['text'].replace(donor,target)
      if c['type']=='pcb_silkscreen_text' and 'text' in c: c['text']=c['text'].replace(donor,target)
      new.append(c)
  d+=new
  # ports to pad centers
  for e in d:
    if e['type']=='pcb_port' and e['pcb_component_id']==tid:
      pad=[p for p in new if p['type']=='pcb_smtpad' and p.get('pcb_port_id')==e['pcb_port_id']][0]
      e['x'],e['y']=pad['x'],pad['y']
    if e['type']=='pcb_component' and e['pcb_component_id']==tid:
      e['width'],e['height'],e['rotation']=dc['width'],dc['height'],dc.get('rotation',0)
    if e['type']=='cad_component' and e['pcb_component_id']==tid:
      dcad=[x for x in d if x['type']=='cad_component' and x['pcb_component_id']==did][0]
      for k in ('model_obj_url','model_step_url','model_origin_position','size'):
        if k in dcad: e[k]=copy.deepcopy(dcad[k])
      e['rotation']=copy.deepcopy(dcad['rotation'])
    if e['type']=='source_component' and e['name']==target:
      e['manufacturer_part_number']='0402WGF1002TCE'; e['supplier_part_numbers']={'jlcpcb':['C25744']}
  # paste refs: fix pcb_smtpad_id links in pastes
  return d
