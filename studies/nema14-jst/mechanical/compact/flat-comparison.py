"""Render both measured part pairs with the same orthographic camera and pixels per mm."""
from pathlib import Path
import argparse, hashlib, json, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import trimesh

parser=argparse.ArgumentParser()
parser.add_argument("reference_cache",type=Path)
args=parser.parse_args()
here=Path(__file__).resolve().parent
catalog_url="https://motorcontrol.tscircuit.com/assets/nema17-flat-top-enclosure/"
cache=args.reference_cache
cache.mkdir(parents=True,exist_ok=True)
def fetch(name):
    file=cache/name
    if not file.exists():file.write_bytes(urllib.request.urlopen(catalog_url+name).read())
    return file
catalog=json.loads(fetch("catalog.json").read_text())
assert catalog==json.loads((here/"motorcontrol-reference.json").read_text())
assert catalog["revision"]=="r2" and catalog["board_revision"]=="1.0.58"
for name,digest in catalog["sha256"].items():
    assert hashlib.sha256(fetch(name).read_bytes()).hexdigest()==digest
ref=[fetch(catalog["parts"][i]["stl"]) for i in [1,0]]
pairs=[ref,[here/"spacer-tray.stl",here/"flat-cover.stl"]]
palette=np.array([[134,151,166],[65,81,97]])
def normalized(v):
    v=np.array(v,dtype=float)
    return v/np.linalg.norm(v)
def render(files,direction,spread,top):
    # Triangles are depth-tested so LED holes, port recesses and the seam retain their exact geometry.
    W,H=782,330
    depth=np.full((H*2,W*2),-np.inf)
    color=np.zeros((H*2,W*2,3),dtype=np.uint8)+248
    v=normalized(direction)
    u=np.array([1.,0.,0.]) if top else normalized(np.cross([0,0,1],v))
    up=normalized(np.cross(v,u))
    scale=2*(6.55 if top else 7.70)
    light=normalized([.45,-.2,1])
    for i,f in enumerate(files):
        m=trimesh.load_mesh(f)
        xyz=m.triangles.copy()
        xyz[:,:,2]+=spread*i-(0 if top else (6+spread/2))
        coords=np.stack([W+xyz@u*scale,H-xyz@up*scale,xyz@v],axis=2)
        for tri,n in zip(coords,m.face_normals):
            if n@v<=1e-7:continue
            x,y,z=tri.T
            x0,y0=max(0,int(np.floor(min(x)))),max(0,int(np.floor(min(y))))
            x1,y1=min(W*2,int(np.ceil(max(x)))+1),min(H*2,int(np.ceil(max(y)))+1)
            if x0>=x1 or y0>=y1:continue
            X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5)
            det=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
            if abs(det)<1e-7:continue
            a=((y[1]-y[2])*(X-x[2])+(x[2]-x[1])*(Y-y[2]))/det
            b=((y[2]-y[0])*(X-x[2])+(x[0]-x[2])*(Y-y[2]))/det
            c=1-a-b;d=a*z[0]+b*z[1]+c*z[2]
            region=depth[y0:y1,x0:x1];visible=(a>=0)&(b>=0)&(c>=0)&(d>region)
            region[visible]=d[visible]
            color[y0:y1,x0:x1][visible]=np.clip(palette[i]*(.69+.32*max(0,n@light)),0,255)
    return Image.fromarray(color).resize((W,H),Image.Resampling.LANCZOS)
art=Image.new("RGB",(1660,1390),"#f8f8f8");draw=ImageDraw.Draw(art)
def label(x,y,t,size=23,bold=False):
    f=Path("/System/Library/Fonts/Supplemental")/("Arial Bold.ttf" if bold else "Arial.ttf")
    font=ImageFont.truetype(str(f) if f.exists() else ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),size)
    draw.text((x,y),t,font=font,anchor="lt",fill="#213c49")
label(55,35,"Flat-top cover and spacer tray",47,True)
label(55,110,"NEMA17  ·  Motorcontrol Assets",30,True);label(850,110,"NEMA14 JST  ·  PR #3",30,True)
label(55,158,"45.30 × 45.32 × 12.30 mm   /   cover r2 + spacer r1",21)
label(850,158,"35.00 × 35.00 × 15.80 mm   /   two long-bolt pockets",21)
for k,(desc,d,spread,top) in enumerate([("Port faces  ·  +X / +Y",[1,1,.62],0,False),("LED side  ·  cover lifted 6 mm",[-1,-.45,.54],6,False),("Crown  ·  viewed along Z",[0,0,1],0,True)]):
    y=214+k*376
    label(55,y,desc,20,True)
    for col,files in enumerate(pairs):art.paste(render(files,d,spread,top),(42+795*col,y+28))
draw.line((830,96,830,1335),fill="#c6ced2",width=2)
label(55,1350,"Matching views and physical scale within each row. Shells shown without board or fasteners.",20)
art.save(here/"flat-top-comparison.png")
