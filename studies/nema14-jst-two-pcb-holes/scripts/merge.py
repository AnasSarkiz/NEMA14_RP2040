import sys,json,math,copy; sys.path.insert(0,'/home/claude/scripts')
from conn import *
base=load(sys.argv[1]); routed=json.load(open(sys.argv[2])); out=sys.argv[3]
kn={e['name']:e for e in base if e['type']=='source_net'}
vias_exist=[e for e in base if e['type']=='pcb_via']
d=copy.deepcopy(base); nv=0;nt=0;bad=[]
for cname,trs in routed.items():
  net=cname.split('__')[0]; sn=kn[net]
  for ti,t in enumerate(trs):
    cur=[];pieces=[]
    for p in t['route']:
      if p['route_type']=='wire':
        cur.append({'route_type':'wire','x':p['x'],'y':p['y'],'layer':p['layer'],'width':p['width']})
      elif p['route_type']=='via':
        if len(cur)>1: pieces.append(cur)
        cur=[]
        d.append({'type':'pcb_via','pcb_via_id':f'usb_sym_rvia_{cname}_{ti}_{nv}','x':p['x'],'y':p['y'],'outer_diameter':p.get('via_diameter',0.45),'hole_diameter':p.get('via_hole_diameter',0.3),'layers':['top','inner1','inner2','bottom'],'topmost_drill_layer':'top','bottommost_drill_layer':'bottom','through_hole':True,'tented_on_top':True,'tented_on_bottom':True,'source_net_id':sn['source_net_id'],'subcircuit_connectivity_map_key':sn['subcircuit_connectivity_map_key'],'subcircuit_id':'subcircuit_source_group_0'}); nv+=1
      elif p['route_type']=='through_obstacle':
        if len(cur)>1: pieces.append(cur)
        cur=[]
        if p.get('from_layer')!=p.get('to_layer'):
          x,y=p['start']['x'],p['start']['y']
          ok=any(math.hypot(v['x']-x,v['y']-y)<v['outer_diameter']/2 and v['subcircuit_connectivity_map_key']==sn['subcircuit_connectivity_map_key'] for v in vias_exist)
          if not ok: bad.append((cname,x,y))
    if len(cur)>1: pieces.append(cur)
    for k,pc in enumerate(pieces):
      # drop zero-length
      pts=[pc[0]]+[q for a,q in zip(pc,pc[1:]) if math.hypot(q['x']-a['x'],q['y']-a['y'])>1e-6 or q['layer']!=a['layer']]
      if len(pts)<2: continue
      d.append({'type':'pcb_trace','pcb_trace_id':f'usb_sym_rt_{cname}_{ti}_{k}','route':pts,'pcb_port_ids':[],'source_net_id':sn['source_net_id'],'subcircuit_connectivity_map_key':sn['subcircuit_connectivity_map_key'],'subcircuit_id':'subcircuit_source_group_0'}); nt+=1
print('merged traces',nt,'vias',nv,'unbacked layer changes',bad)
json.dump(d,open(out,'w'))
