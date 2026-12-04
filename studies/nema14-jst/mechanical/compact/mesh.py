"""Build the fitted mesh and supplier-body bounds from native Circuit JSON OBJ transforms."""
import argparse,hashlib,json,math,struct,urllib.request
from pathlib import Path
args=argparse.ArgumentParser()
args.add_argument("--model-cache",type=Path,required=True)
opts=args.parse_args()
board=json.loads(Path("board.circuit.json").read_text())
manifest=json.loads(Path("model-hashes.json").read_text())
names={r["source_component_id"]:r["name"] for r in board if r["type"]=="source_component"}
bounds={}; meshes={"electronics":[],"jst":[],"usb":[]}
for part in (r for r in board if r["type"]=="cad_component"):
    name=names[part["source_component_id"]]
    url=part["model_obj_url"].split("?cachebust_origin=")[0].split("&cachebust_origin=")[0]
    target=opts.model_cache/(manifest[url]+".obj")
    if not target.exists():
        opts.model_cache.mkdir(parents=True,exist_ok=True)
        raw=urllib.request.urlopen(url,timeout=45).read()
        if hashlib.sha256(raw).hexdigest()!=manifest[url]:raise ValueError(url)
        target.write_bytes(raw)
    raw=target.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==manifest[url]
    verts=[];tris=[]
    for row in raw.decode().splitlines():
        if row.startswith("v "):
            x,y,z=[float(v)-part["model_origin_position"][a] for a,v in zip("xyz",row.split()[1:4])]
            for a in "xyz":
                angle=math.radians(part["rotation"][a]);c=math.cos(angle);s=math.sin(angle)
                x,y,z=(x,c*y-s*z,s*y+c*z) if a=="x" else (c*x+s*z,y,-s*x+c*z) if a=="y" else (c*x-s*y,s*x+c*y,z)
            verts.append([x+part["position"]["x"],y+part["position"]["y"],z+part["position"]["z"]+7.1])
        elif row.startswith("f "):
            ix=[int(t.split("/")[0])-1 for t in row.split()[1:]]
            tris.extend([ix[0],ix[i],ix[i+1]] for i in range(1,len(ix)-1))
    bounds[name]=[[min(p[i]for p in verts),max(p[i]for p in verts)]for i in range(3)]
    if name=="J_DATA":continue
    group="usb" if name=="J_PD" else "jst" if name=="J_MOTOR" else "electronics"
    if group=="usb":
        for v in verts:v[0]-=part["position"]["x"]
    meshes[group].extend(tuple(verts[i]for i in t) for t in tris)
for group,tris in meshes.items():
    with open(group+".stl","wb")as f:
        f.write(bytes(80)+struct.pack("<I",len(tris)))
        for a,b,c in tris:f.write(struct.pack("<12fH",0,0,0,*a,*b,*c,0))
Path("fitted-bounds.json").write_text(json.dumps(bounds,indent=2)+"\n")
print(len(bounds),"fitted models")
