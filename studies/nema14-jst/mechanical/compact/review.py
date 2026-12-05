"""Rebuild compact enclosure meshes, the native assembly, review views, and coupon."""
from pathlib import Path
import argparse,json,math,platform,re,shutil,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
study=Path(__file__).resolve().parent
mac=Path("/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD")
exe=["arch","-x86_64",str(mac)]if platform.system()=="Darwin" and mac.exists()else[shutil.which("openscad")or"openscad"]
def invoke(args,empty=False):
    res=subprocess.run([*exe,*args,str(study/"assembly.scad")],capture_output=True,text=True)
    if "ERROR:" in res.stderr or "WARNING:" in res.stderr:raise RuntimeError(res.stderr)
    if empty:
        if "empty" not in res.stderr.lower():raise RuntimeError(res.stderr)
    elif res.returncode:raise RuntimeError(res.stderr)
def define(k,v):return ["-D",f"{k}={json.dumps(v)}"]
def view(item):
    name,travel,tools,old=item
    invoke(["--imgsize=920,690","--projection=o","--colorscheme=Tomorrow","--camera=7,-1,6,70,0,107,110",*define("mode","assembled"),*define("opening_style","old" if old else "tool"),*define("show_grip",tools),*define("service_travel",travel),"-o",str(study/(name+".png"))])
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--solids-only",action="store_true",help="Build and test all solids without rendering presentation PNGs")
if not parser.parse_args().solids_only:
    with ThreadPoolExecutor(max_workers=2)as pool:list(pool.map(view,[("large-window",0,False,True),("compact-seated",0,False,False),("compact-gripped",0,True,False),("compact-withdrawn",10,True,False)]))
j=json.loads((study/"board.circuit.json").read_text());solid_results={}
empty_modes={"motor-fit","interference","board-fit","cover-approach","registration","usb-travel"}
fitted=list(json.loads((study/"fitted-bounds.json").read_text()).values())
with tempfile.TemporaryDirectory() as tmp:
    def mesh(mode):
        dest=Path(tmp)/(mode+".stl");invoke(["--export-format","asciistl",*define("mode",mode),*define("actual_bounds",fitted),"-o",str(dest)],empty=mode in empty_modes)
        if mode in empty_modes:return mode,[]
        if mode in {"base","lid"}:shutil.copy(dest,study/("spacer-tray.stl" if mode=="base" else "flat-cover.stl"))
        if mode in {"reach-tray","reach-cover"}:shutil.copy(dest,study/(mode+".stl"))
        if mode=="service-coupon":shutil.copy(dest,study/"wall-coupon.stl")
        pts=[list(map(float,m.split()))for m in re.findall(r"vertex\s+([^\n]+)",dest.read_text())]
        return mode,[pts[i:i+3]for i in range(0,len(pts),3)]
    colors={"base":[.39,.45,.52],"lid":[.23,.27,.32],"receiver":[.45,.48,.50],"sleeves":[.59,.46,.65],"short":[.69,.40,.18],"long":[.18,.43,.52],"housing":[.94,.92,.85],"usb-pd":[.25,.49,.61],"usb-data":[.81,.53,.33]}
    colors.update({"motor-frame":[.28,.32,.36],"motor-shaft":[.73,.75,.77],
                   "lead-a-plus":[.12,.12,.13],"lead-a-minus":[.15,.48,.28],
                   "lead-b-plus":[.7,.16,.15],"lead-b-minus":[.15,.3,.62]})
    with ThreadPoolExecutor(max_workers=2)as pool:results=dict(pool.map(mesh,[*colors,"control",*sorted(empty_modes),"service-coupon","reach-tray","reach-cover"]))
    def vol(tris):
        return abs(sum(sum(a[i]*(b[(i+1)%3]*c[(i+2)%3]-b[(i+2)%3]*c[(i+1)%3])for i in range(3))for a,b,c in tris)/6)
    assert abs(vol(results["control"])-.512)<.0005 and not results["interference"]
    for mode,color in colors.items():
        source="compact_mechanical_"+mode
        geom={"type":"createGeom3","polygons":[{"vertices":[[round(x,5),round(y,5),round(z-7.1,5)]for x,y,z in tri]} for tri in results[mode]]}
        j.extend([{"type":"source_component","source_component_id":source,"ftype":"simple_chip","name":"CASE_"+mode.upper(),"display_name":("Bench receiver; motor rear face unverified" if mode=="receiver"else "Motor body envelope; rear mounting assumed" if mode=="motor-frame" else "Mechanical "+mode)},
              {"type":"cad_component","cad_component_id":source+"_cad","source_component_id":source,"position":{"x":0,"y":0,"z":0},"rotation":{"x":0,"y":0,"z":0},"layer":"top","model_origin_position":{"x":0,"y":0,"z":0},"anchor_alignment":"center","model_unit_to_mm_scale_factor":1,"model_jscad":{"type":"colorize","color":color,"shape":geom}}])
    solid_results={"known_collision_mm3":vol(results["control"]),"continuous_sweep_vs_fastened_enclosure":"empty","wall_coupon_volume_mm3":vol(results["service-coupon"]),"empty_intersections":sorted(empty_modes),"assembly_meshes":{k:len(results[k])for k in colors}}
(study/"assembly.circuit.json").write_text(json.dumps(j,separators=(",",":"))+"\n")
(study/"solid-checks.json").write_text(json.dumps(solid_results,indent=2)+"\n")
print(solid_results)
