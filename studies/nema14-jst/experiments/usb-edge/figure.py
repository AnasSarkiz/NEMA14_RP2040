"""Original drawing from native geometry; body projections are convex OBJ envelopes."""
from pathlib import Path
import json,math,hashlib,gzip,importlib.util
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle,Polygon as Patch
from shapely.geometry import MultiPoint
ROOT=Path(__file__).resolve().parents[2];A=ROOT/'artifacts/iteration-15'
def load(p):return json.loads(p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes()))
j=load(A/'datum.circuit.json');a=load(A/'audit.json');sol=load(A/'solids.json');catalog=load(ROOT/'src/jlcpcb-catalog.json');sc={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};pcs={e['source_component_id']:e for e in j if e['type']=='pcb_component'}
def transform(q,e):
 q=[q[k]-e['model_origin_position'][s] for k,s in enumerate('xyz')]
 for s in 'xyz':
  t=math.radians(e['rotation'][s]);c,z=math.cos(t),math.sin(t);x,y,v=q;q=[x,c*y-z*v,z*y+c*v] if s=='x' else [c*x+z*v,y,-z*x+c*v] if s=='y' else [c*x-z*y,z*x+c*y,v]
 return [q[k]+e['position'][s] for k,s in enumerate('xyz')]
points={}
for e in j:
 if e['type']!='cad_component' or not e.get('model_obj_url'):continue
 n=sc[e['source_component_id']];part=catalog['parts']['C165948' if n in ['J_PD','J_DATA'] else catalog['components'][n]];p=ROOT/next(x for x in part['modelFiles'] if x.endswith('.obj'));assert hashlib.sha256(p.read_bytes()).hexdigest()==part['sha256']['obj'];points[n]=[transform(list(map(float,l.split()[1:4])),e) for l in p.read_text().splitlines() if l.startswith('v ')]
fig=plt.figure(figsize=(13,7.5),layout='constrained');gs=fig.add_gridspec(2,2,width_ratios=[1.25,1]);ax=fig.add_subplot(gs[:,0]);side=fig.add_subplot(gs[0,1]);note=fig.add_subplot(gs[1,1]);note.axis('off')
ax.add_patch(Rectangle((-17.5,-17.5),35,35,fc='#fafaf8',ec='#111',lw=1.7));hits={v['part'] for u in sol['cases']['datum']['USB'].values() for v in u['other_fitted_body_intersections']}
for n,v in points.items():
 pc=pcs[next(e['source_component_id'] for e in j if e['type']=='source_component' and e['name']==n)]
 if pc.get('do_not_place'):continue
 p=MultiPoint([(q[0],q[1]) for q in v]).convex_hull
 if p.geom_type!='Polygon':continue
 color='#e48682' if n in hits else '#c7cdd4';usb=n in ['J_PD','J_DATA'];color='#67bacb' if usb else color
 ax.add_patch(Patch(list(p.exterior.coords),fc=color,ec='#174657' if usb else '#7d858b',lw=.8,alpha=.7 if usb else .55))
 if n in ['BZ1','U_FLASH']:ax.text(p.centroid.x,p.centroid.y,n,fontsize=7,ha='center',zorder=4)
for x in [-13,13]:
 for y in [-13,13]:ax.add_patch(Circle((x,y),3.2,fc='none',ec='#ef9a31',lw=1.3));ax.add_patch(Circle((x,y),1.6,fc='white',ec='#999',lw=.6))
for n,sgn,x in [('Power',1,.15),('Data',-1,-4.55)]:ax.annotate(n,xy=(x,sgn*18),xytext=(x,sgn*21),ha='center',color='#12536b',fontsize=11,arrowprops={'arrowstyle':'->','color':'#12536b'})
ax.text(18,-3.3,'JST →',ha='left',va='center',color='#12536b');ax.set(xlim=(-20,24),ylim=(-23,23),aspect='equal',xlabel='X (mm)',ylabel='Y (mm)',title='NEMA14 JST — manufacturer edge datum\nPlacement comparison; rejected');ax.grid(alpha=.15)
v=points['J_PD'];h=MultiPoint([(q[1],q[2]) for q in v]).convex_hull;side.add_patch(Patch(list(h.exterior.coords),fc='#67bacb',ec='#174657',alpha=.5));side.add_patch(Rectangle((8.5,-.8),9,1.6,fc='#e6d3a3',ec='#8a754a'));side.axvline(17.5,color='#111',ls='--',lw=1);face=max(q[1] for q in v);side.axvline(face,color='#12536b',lw=.8);side.annotate('CAD shell overhang 0.4656 mm',xy=(17.73,4.4),xytext=(12.4,5.3),arrowprops={'arrowstyle':'->'},fontsize=9)
side.annotate('',xy=(17.5,4.3),xytext=(face,4.3),arrowprops={'arrowstyle':'|-|'})
side.plot([15.389698-.8999982,15.389698+.8999982],[.83,.83],color='#ae622f',lw=3);side.annotate('Nearest slot copper edge\n1.2103 mm inside PCB',xy=(16.2896962,.83),xytext=(13.3,2),arrowprops={'arrowstyle':'->'},fontsize=9)
side.set(xlim=(8.5,19.1),ylim=(-1.5,6.2),xlabel='Power connector Y (mm)',ylabel='Z (mm)',title='Side projection — same native transform');side.grid(alpha=.15)
text='''VERIFIED\n35 × 35 mm outline; four screw reserves retained\nHRO peg → edge: 5.7900 mm on both sides\nDrawing face overhang: 0.4900 mm nominal\nAll lands + 4 retention slots per USB on PCB\nMinimum slot drill edge: 1.5103 mm\nShell → screw reserve: ≥ 0.7800 mm\n\nBLOCKED\n37 copper-spacing findings (34 overlaps)\n8 fitted body-pair intersections, including Data/BZ1\n18 courtyard conflicts; 2 native outline errors\n\nPlacement only: 0 traces / 0 vias / 70 open nets\nNo selected USB cable or enclosure CAD; fit unverified\nBodies shown as convex OBJ projections. STEP\nintersection evidence is in solids.json. Not a fab drawing.'''
note.text(.01,.98,text,va='top',fontsize=10,linespacing=1.4)
fig.savefig(A/'usb-edge-review.png',dpi=170);fig.savefig(A/'usb-edge-review.svg');plt.close(fig)
