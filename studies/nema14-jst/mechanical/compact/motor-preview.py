"""Render two installed views and the native top copper directly from assembly.circuit.json."""
from pathlib import Path
import json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont

folder=Path(__file__).parent
records=json.loads((folder/'assembly.circuit.json').read_text())
def row(kind):return [r for r in records if r['type']==kind]
def unit(v):
    v=np.array(v,float)
    return v/np.linalg.norm(v)
def motor_view(camera):
    v=unit(camera);u=unit(np.cross([0,0,1],v));up=unit(np.cross(v,u))
    tris=[];colors=[]
    for body in row('cad_component'):
        if not body['cad_component_id'].startswith('compact_mechanical_'):continue
        mesh=body['model_jscad']
        p=np.array([f['vertices'] for f in mesh['shape']['polygons']])
        normals=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-15)
        keep=normals@v>1e-8
        tris.append(np.stack((p@u,-p@up,p@v),axis=-1)[keep])
        shade=.62+.38*np.maximum(0,normals[keep]@unit([.65,.50,1]))
        colors.append(np.clip(255*shade[:,None]*mesh['color'][:3],0,255).astype('uint8'))
    triangles=np.concatenate(tris);colors=np.concatenate(colors)
    pts=triangles[:,:,:2];lo=pts.min(axis=(0,1));hi=pts.max(axis=(0,1))
    im=Image.new('RGB',(900,930),'#f5f7f6');draw=ImageDraw.Draw(im)
    scale=min(840/(hi[0]-lo[0]),870/(hi[1]-lo[1]))
    xy=(pts-(lo+hi)/2)*scale+[450,465]
    pixels=np.array(im);depth=np.full((im.height,im.width),-np.inf)
    for triangle,verts,col in zip(triangles,xy,colors):
        x,y=verts.T;z=triangle[:,2]
        x0,y0=np.maximum([0,0],np.floor(verts.min(axis=0)).astype(int))
        x1,y1=np.minimum(im.size,np.ceil(verts.max(axis=0)).astype(int)+1)
        if x1<=x0 or y1<=y0:continue
        det=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if abs(det)<1e-9:continue
        X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5)
        a=((y[1]-y[2])*(X-x[2])+(x[2]-x[1])*(Y-y[2]))/det
        b=((y[2]-y[0])*(X-x[2])+(x[0]-x[2])*(Y-y[2]))/det
        c=1-a-b;dist=a*z[0]+b*z[1]+c*z[2]
        d=depth[y0:y1,x0:x1];visible=(a>=0)&(b>=0)&(c>=0)&(dist>d)
        pixels[y0:y1,x0:x1][visible]=col
        d[visible]=dist[visible]
    return Image.fromarray(pixels).resize((450,465),Image.Resampling.LANCZOS)
def copper():
    img=Image.new('RGB',(862,862),'#f5f7f6');draw=ImageDraw.Draw(img)
    def pos(x,y):return (431+x*25,431-y*25)
    def rect(x,y,w,h):
        return [pos(x-w/2,y+h/2),pos(x+w/2,y-h/2)]
    draw.rectangle(rect(0,0,31.4,31.4),fill='#285b51')
    for e in row('pcb_smtpad'):
        if e['layer']!='top':continue
        if e.get('points'):
            draw.polygon([pos(p['x'],p['y']) for p in e['points']],fill='#a0b7a8');continue
        w=e.get('width',2*e.get('radius',0));h=e.get('height',2*e.get('radius',0))
        if abs(e.get('ccw_rotation',0))%180==90:w,h=h,w
        d=rect(e['x'],e['y'],w,h)
        (draw.ellipse if e['shape']=='circle' else draw.rectangle)(d,fill='#a0b7a8')
    for e in row('pcb_hole'):
        d=e['hole_diameter'];draw.ellipse(rect(e['x'],e['y'],d,d),fill='#f5f7f6')
    for trace in row('pcb_trace'):
        for a,b in zip(trace['route'],trace['route'][1:]):
            if a['layer']==b['layer']=='top':
                draw.line([pos(a['x'],a['y']),pos(b['x'],b['y'])],fill='#e3bb64',width=max(2,round(25*a['width'])))
    for via in row('pcb_via'):
        x,y=via['x'],via['y'];od=via['outer_diameter'];drill=via['hole_diameter']
        draw.ellipse(rect(x,y,od,od),fill='#f3d9a7')
        draw.ellipse(rect(x,y,drill,drill),fill='#26403c')
    return img.resize((428,428),Image.Resampling.LANCZOS)
sheet=Image.new('RGB',(1470,695),'#f5f7f6');d=ImageDraw.Draw(sheet)
def label(x,y,msg,size,bold=False):
    font='DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    try:f=ImageFont.truetype(font,size)
    except OSError:f=ImageFont.load_default(size=size)
    d.text((x,y),msg,fill='#243e46',font=f,anchor='lt')
label(34,23,'NEMA14 JST   /   Motor assembly and routed copper',36,True)
for x,title in [(35,'Connector side'),(512,'Shaft face'),(998,'Top copper · 31.4 mm PCB')]:label(x,102,title,23,True)
sheet.paste(motor_view([1,.85,.55]),(21,142));sheet.paste(motor_view([1,-.6,-.9]),(499,142));sheet.paste(copper(),(985,155))
label(35,614,'Rear interface shown on a bench fixture.',17)
label(512,614,'Four M3 holes on the 26 mm pitch.',17)
label(998,608,'Gold shows top copper and through-via lands.',16)
label(998,637,'The inner ground plane is hidden in this view.',16)
label(998,665,'Development routing. Review open nets before CAM.',14)
label(35,655,'Motor rear mounting, lead exit and harness slack require measurement.',16)
sheet.save(folder/'motor-routing.png')

# Export exterior solids in glTF metres with board Z mapped to viewer Y.
import trimesh
scene=trimesh.Scene()
for body in row('cad_component'):
    if not body['cad_component_id'].startswith('compact_mechanical_'):continue
    model=body['model_jscad']
    points=np.array([f['vertices'] for f in model['shape']['polygons']]).reshape(-1,3)
    points=points[:,[0,2,1]]*.001
    points[:,2]*=-1
    mesh=trimesh.Trimesh(vertices=points,faces=np.arange(len(points)).reshape(-1,3))
    mesh.visual=trimesh.visual.ColorVisuals(mesh=mesh,vertex_colors=[*np.round(np.array(model['color'][:3])*255),255])
    scene.add_geometry(mesh,node_name=body['cad_component_id'][19:-4])
scene.export(folder/'motor-assembly.glb')
