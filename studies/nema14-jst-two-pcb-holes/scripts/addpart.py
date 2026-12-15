import sys,json,copy,itertools; sys.path.insert(0,'/home/claude/scripts')
_ctr=itertools.count(1)
def new_net(d,name):
  sn=[e for e in d if e['type']=='source_net']
  nid=f"source_net_{max(int(e['source_net_id'].split('_')[-1]) for e in sn)+1}"
  key=f"unnamedsubcircuitsubcircuit_source_group_0_connectivity_{name.lower()}"
  t=copy.deepcopy(sn[0]); t.update(source_net_id=nid,name=name,subcircuit_connectivity_map_key=key)
  for k in ('is_power','is_ground','member_source_group_ids'): t.pop(k,None)
  t['member_source_group_ids']=['source_group_0']
  d.append(t); return nid,key
def net_info(d,name):
  e=[e for e in d if e['type']=='source_net' and e['name']==name][0]; return e['source_net_id'],e['subcircuit_connectivity_map_key']
def add_part(d,name,donor,nets,mpn,lcsc,resistance,disp,x,y,rot=90):
  """nets: (net_name_pin1, net_name_pin2). Clones every element of donor."""
  sc=[e for e in d if e['type']=='source_component' and e['name']==donor][0]; sid=sc['source_component_id']
  pcids={e['pcb_component_id'] for e in d if e['type']=='pcb_component' and e['source_component_id']==sid}
  sps={e['source_port_id'] for e in d if e['type']=='source_port' and e['source_component_id']==sid}
  grab=[e for e in d if e.get('source_component_id')==sid or e.get('pcb_component_id') in pcids or e.get('source_port_id') in sps or (e['type']=='source_trace' and set(e.get('connected_source_port_ids',[]))&sps)]
  grab=[e for e in grab if e['type']!='schematic_port' and e['type']!='schematic_component']
  tag=f"_{name.lower()}"
  idkeys=[k for k in set(k for e in grab for k in e) if k.endswith('_id') and k not in('subcircuit_id','source_group_id','schematic_sheet_id','schematic_group_id')]
  out=[]
  donor_c=[e for e in grab if e['type']=='pcb_component'][0]
  dx=x-donor_c['center']['x']; dy=y-donor_c['center']['y']
  from moves import shift_el
  for e in grab:
    n=copy.deepcopy(e)
    for k in idkeys:
      if k in n and isinstance(n[k],str) and not k.startswith('source_net'): n[k]=n[k]+tag
    if 'connected_source_port_ids' in n: n['connected_source_port_ids']=[p+tag for p in n['connected_source_port_ids']]
    if 'pcb_port_ids' in n: n['pcb_port_ids']=[p+tag for p in n['pcb_port_ids']]
    out.append(n)
  pinnet={}
  for n in out:
    if n['type']=='source_port':
      nn=nets[0] if n['pin_number']==1 else nets[1]
      nid,key=net_info(d,nn); n['subcircuit_connectivity_map_key']=key; pinnet[n['source_port_id']]=(nid,key,nn)
  for n in out:
    if n['type']=='source_component':
      n.update(name=name,manufacturer_part_number=mpn,supplier_part_numbers={'jlcpcb':[lcsc]},resistance=resistance,display_resistance=disp)
    if n['type']=='source_trace':
      p=n['connected_source_port_ids'][0]; nid,key,nn=pinnet[p]
      n['connected_source_net_ids']=[nid]; n['subcircuit_connectivity_map_key']=key
      n['display_name']=f".{name} > .pin{1 if p.startswith('source_port') and n['display_name'].find('pin1')>=0 else 2} to net.{nn}"
    if n['type'] in('pcb_fabrication_note_text','pcb_silkscreen_text') and n.get('text')==donor: n['text']=name
    if n['type']=='cad_component': n['model_obj_url']=n['model_obj_url'].replace('C25744',lcsc) if lcsc in('C25744',) else n['model_obj_url']
  d.extend(out)
  # apply rotation/position via moves.place
  from moves import place
  d[:]=place(d,name,x,y,rot)
  return d
def to_bottom(d,name):
  sc=[e for e in d if e['type']=='source_component' and e['name']==name][0]; sid=sc['source_component_id']
  pcid=[e for e in d if e['type']=='pcb_component' and e['source_component_id']==sid][0]['pcb_component_id']
  for e in d:
    if e.get('pcb_component_id')!=pcid: continue
    if e['type']=='pcb_port': e['layers']=['bottom']
    elif e['type']=='cad_component':
      e['layer']='bottom'; e['position']['z']=-0.8; e['rotation']['y']=180
    elif 'layer' in e: e['layer']='bottom'
  return d
def to_top(d,name):
  sc=[e for e in d if e['type']=='source_component' and e['name']==name][0]; sid=sc['source_component_id']
  pcid=[e for e in d if e['type']=='pcb_component' and e['source_component_id']==sid][0]['pcb_component_id']
  for e in d:
    if e.get('pcb_component_id')!=pcid: continue
    if e['type']=='pcb_port': e['layers']=['top']
    elif e['type']=='cad_component':
      e['layer']='top'; e['position']['z']=0.8; e['rotation']['y']=0
    elif 'layer' in e: e['layer']='top'
  return d
