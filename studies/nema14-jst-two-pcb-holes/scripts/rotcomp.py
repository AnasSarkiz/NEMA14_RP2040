import json,sys,math
def rotcomp(d,name,deg,newc):
  sc=next(e for e in d if e['type']=='source_component' and e['name']==name)
  pc=next(e for e in d if e['type']=='pcb_component' and e['source_component_id']==sc['source_component_id'])
  cx,cy=pc['center']['x'],pc['center']['y']; a=math.radians(deg); ca,sa=math.cos(a),math.sin(a)
  def tf(o):
    x,y=o['x']-cx,o['y']-cy; o['x']=newc[0]+x*ca-y*sa; o['y']=newc[1]+x*sa+y*ca
  def walk(o):
    if isinstance(o,dict):
      if isinstance(o.get('x'),(int,float)) and isinstance(o.get('y'),(int,float)): tf(o)
      for k,v in o.items():
        if isinstance(v,(dict,list)): walk(v)
    elif isinstance(o,list):
      for v in o: walk(v)
  for e in d:
    if e.get('pcb_component_id')==pc['pcb_component_id']:
      if e['type']=='pcb_component':
        e['rotation']=(e.get('rotation',0)+deg)%360; e['center']={'x':newc[0],'y':newc[1]}; e['display_offset_x'],e['display_offset_y']=newc
        w,h=e['width'],e['height']
        if deg%180: e['width'],e['height']=h,w
      elif e['type']=='cad_component':
        e['rotation']['z']=(e['rotation']['z']+deg)%360; e['position']['x'],e['position']['y']=newc
      elif e['type']=='pcb_smtpad':
        walk(e)
        if deg%180: e['width'],e['height']=e['height'],e['width']
      elif e['type']=='pcb_solder_paste':
        walk(e)
        if deg%180: e['width'],e['height']=e['height'],e['width']
      else: walk(e)
