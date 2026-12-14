import sys,json; sys.path.insert(0,'/home/claude/scripts')
from conn import *
d=load(sys.argv[1]); out=sys.argv[2]; DX=float(sys.argv[3])
drop={'compact_routed_trace_486','compact_routed_trace_487','compact_routed_via_266'}
d=[e for e in d if (e.get('pcb_trace_id') or e.get('pcb_via_id')) not in drop]
src,pc,cid,sp,pp,net=maps(d)
def port(n): return [p for p,e in pp.items() if pc.get(e['pcb_component_id'])=='J_DATA' and sp[e['source_port_id']]['name']==n][0]
sn=[e for e in d if e['type']=='source_net' and e['name']=='USB_DP'][0]
dp1=10.6+DX; dp2=9.6+DX; Y=7.75
def tr(tid,pts,p):
  return {'type':'pcb_trace','pcb_trace_id':tid,'route':[dict(route_type='wire',x=x,y=y,layer='top',width=0.17,**({'start_pcb_port_id':p} if i==0 else {})) for i,(x,y) in enumerate(pts)],'pcb_port_ids':[p],'source_net_id':sn['source_net_id'],'subcircuit_connectivity_map_key':sn['subcircuit_connectivity_map_key'],'subcircuit_id':'subcircuit_source_group_0'}
d.append(tr('usb_sym_hand_USB_DP1',[(dp1,8.642),(dp1,Y),(11.124,Y),(11.124,6.954)],port('DP1')))
d.append(tr('usb_sym_hand_USB_DP2',[(dp2,8.642),(dp2,Y),(dp1,Y)],port('DP2')))
its,kn=items(d)
ids={i['id'] for i in its if i['kind']=='seg' and str(i['id'][0]).startswith('usb_sym_hand')}
v=violations(its,clear=0.15,only=ids)
print('hand DP violations',[(dd,kn.get(b['net']),b['comp'],b['kind'],b['id'] if b['kind']!='seg' else b['id'][0]) for dd,a,b in v])
json.dump(d,open(out,'w'))
