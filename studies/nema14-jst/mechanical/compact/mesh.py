"""Build the fitted mesh and supplier-body bounds from native Circuit JSON OBJ transforms."""
import argparse,hashlib,json,math,struct,urllib.request
from pathlib import Path
args=argparse.ArgumentParser()
source=args.add_mutually_exclusive_group(required=True)
source.add_argument("--model-cache",type=Path,help="Download missing objects into this content-addressed cache")
source.add_argument("--supplier-dirs",type=Path,nargs="+",help="Resolve all pinned objects from local supplier imports")
opts=args.parse_args()
board=json.loads(Path("board.circuit.json").read_text())
manifest=json.loads(Path("model-hashes.json").read_text())
local_models={}
for supplier_dir in opts.supplier_dirs or []:
    for obj in sorted(supplier_dir.glob("*/*.obj")):
        local_models[hashlib.sha256(obj.read_bytes()).hexdigest()]=obj
names={r["source_component_id"]:r["name"] for r in board if r["type"]=="source_component"}
bounds={}; meshes={"electronics":[],"jst":[],"usb":[]}
for part in (r for r in board if r["type"]=="cad_component"):
    name=names[part["source_component_id"]]
    url=part["model_obj_url"].split("?cachebust_origin=")[0].split("&cachebust_origin=")[0]
    digest=manifest[url]
    if opts.supplier_dirs:
        if digest not in local_models:
            raise FileNotFoundError(f"No supplier OBJ matching {url} (SHA-256 {digest})")
        target=local_models[digest]
    else:
        target=opts.model_cache/(digest+".obj")
        if not target.exists():
            opts.model_cache.mkdir(parents=True,exist_ok=True)
            raw=urllib.request.urlopen(url,timeout=45).read()
            if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError(url)
            target.write_bytes(raw)
    raw=target.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError(f"Model hash mismatch: {target}")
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
