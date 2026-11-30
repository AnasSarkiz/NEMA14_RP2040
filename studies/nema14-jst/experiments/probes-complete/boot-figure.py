from pathlib import Path
import json,sys,importlib.util
from shapely.geometry import Point,Polygon,box,shape
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-23';j=json.load(open(R/'artifacts/iteration-21/candidate.circuit.json'));s=json.load(open(A/'BOOT-blocker.json'));sys.path.insert(0,str(R/'scripts'));q=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(q);q.loader.exec_module(cu);pd=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pd({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
sc={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};pc={e['pcb_component_id']:sc.get(e['source_component_id']) for e in j if e['type']=='pcb_component'};pp={e['pcb_port_id']:e for e in j if e['type']=='pcb_port'};sp={e['source_port_id']:e for e in j if e['type']=='source_port'};region=box(-17.5,15.5,-11.5,17.5)
def xy(x,y):return (60+(x+17.5)*150,80+(17.5-y)*150)
def path(g):
 g=g.intersection(region)
 if g.is_empty:return ''
 if hasattr(g,'geoms'):return ' '.join(path(p) for p in g.geoms)
 if g.geom_type!='Polygon':return ''
 out=[]
 for ring in [g.exterior,*g.interiors]:
  pts=[xy(x,y) for x,y in ring.coords];out.append('M'+' L'.join(f'{x:.3f},{y:.3f}' for x,y in pts)+' Z')
 return ' '.join(out)
def text(x,y,t,size=13,color='#202f45'):a,b=xy(x,y);return f'<text x="{a:.3f}" y="{b:.3f}" font-size="{size}" fill="{color}">{t}</text>'
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="490" viewBox="0 0 1020 490"><rect width="1020" height="490" fill="#fff"/><style>text{font-family:Arial,sans-serif}</style><defs><pattern id="h" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 8L8 0" stroke="#93a8d5" stroke-width="1"/></pattern></defs><text x="40" y="30" font-size="20">NEMA14 JST — fixed R_BOOT escape diagnostic</text><text x="40" y="54" font-size="13">Actual native pad geometry; stressed 0.192 mm wire; unchanged spacing, edge and screw limits</text>']
square=box(-16.2,9.8,-9.8,16.2);circle=Point(-13,13).buffer(3.2,quad_segs=256)
svg +=[f'<path d="{path(square)}" fill="url(#h)" stroke="#758ab7"/>',f'<path d="{path(circle)}" fill="#b8c8e4" stroke="#415e95"/>',f'<path d="{path(box(-17.5,17.25,-11.5,17.5))}" fill="#eef1f5"/>']
for e in j:
 if e['type']!='pcb_smtpad' or e.get('layer')!='top' or not cu.pad_shape(e).intersects(region):continue
 name=pc.get(e['pcb_component_id']);pin=sp[pp[e['pcb_port_id']]['source_port_id']]['name'];g=cu.pad_shape(e);svg.append(f'<path d="{path(g)}" fill="#d7ab52" stroke="#836526"/>')
 if name in ['R_BOOT','R_RUN']:svg.append(text((g.bounds[0]+g.bounds[2])/2-.2,(g.bounds[1]+g.bounds[3])/2,f'{name}.{pin}',11))
pocket=shape(json.load(open(A/'BOOT-pocket.geojson')));svg +=[f'<path d="{path(pocket)}" fill="#9765d4" fill-opacity=".22" stroke="#7943b7"/>']
for y,color in [(17.154,'#7943b7'),(17.265002,'#c64949')]:
 a,b=xy(-16.05,y);c,d=xy(-13.8,y);svg.append(f'<path d="M{a} {b}L{c} {d}" stroke="{color}" stroke-dasharray="6 4" fill="none"/>')
a,b=xy(-14.0,17.154);c,d=xy(-14.0,17.265002);svg.append(f'<path d="M{a} {b}L{c} {d}" stroke="#c64949" stroke-width="2"/>');svg +=[text(-13.75,17.20,'0.111002 mm upper-exit deficit',12,'#a52e2e'),text(-17.4,16.25,'D_PWR',12),text(-16.1,15.72,'Native square exclusion (unchanged)',13),text(-13.1,15.85,'Actual circular reserve',12)]
a,b=xy(-15.583816,16.749);c,d=xy(-15.583816,15.8);svg +=[f'<path d="M{a} {b}L{c} {d}" stroke="#d06538" stroke-width="3" stroke-dasharray="7 5" fill="none"/>','<text x="40" y="418" font-size="14">Purple pocket: 0.641495 mm²; legal ordinary 0.30/0.55 mm via-axis domain is empty.</text>','<text x="40" y="443" font-size="13">Dashed orange is rejected: clears the physical circle, incurs the pinned native square exclusion.</text>','<text x="40" y="468" font-size="13">No component move, clearance waiver, routed promotion or fabrication acceptance.</text></svg>'];(A/'BOOT-pocket.svg').write_text(''.join(svg))
