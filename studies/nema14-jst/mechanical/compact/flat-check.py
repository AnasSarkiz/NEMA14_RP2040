"""Audit NEMA14 shell and print sections against the native fitted part coordinates."""
from pathlib import Path
import json,math,re
import numpy as np
import trimesh
import manifold3d as manifold
from functools import lru_cache
from shapely.geometry import Polygon,box,Point
from shapely import symmetric_difference_all

here=Path(__file__).resolve().parent
bounds=json.loads((here/"fitted-bounds.json").read_text())
cad=(here/"flat-interfaces.scad").read_text()
def variable(name):
    return json.loads(re.search(r'\b'+name+r'=([^;]+)',cad).group(1))
def mid(name,axis):
    return sum(bounds[name][axis])/2
leds=["D_PWR","D_STATUS"]
assert np.allclose(variable("led_xy"),[[mid(n,0),mid(n,1)] for n in leds])
assert np.allclose(variable("usb"),[mid(n,0)for n in ["J_PD","J_DATA"]])
for n in ["J_PD","J_DATA"]:
    assert abs(bounds[n][1][1]-variable("shell_front_y"))<1e-5
    assert abs(np.diff(bounds[n][0]).item()-variable("usb_shell_w"))<1e-5
    assert abs(np.diff(bounds[n][2]).item()-variable("usb_shell_h"))<1e-5
@lru_cache(maxsize=2)
def solid(m):
    result=manifold.Manifold(manifold.Mesh(np.ascontiguousarray(m.vertices,dtype=np.float32),np.ascontiguousarray(m.faces,dtype=np.uint32)))
    assert result.status()==manifold.Error.NoError and abs(result.volume()-m.volume)<.01
    return result
def cut(m,z):
    section=solid(m).slice(z)
    contours=[Polygon(r) for r in section.to_polygons()]
    profile=symmetric_difference_all(contours) if contours else Polygon()
    assert abs(profile.area-section.area())<.005
    return profile
def print_screen(mesh,flip):
    # Nominal 0.2 mm layers and a 45-degree self-support rule. Test detached islands and bridge reaches.
    lo,hi=mesh.bounds[:,2]
    layers=np.arange(.097,hi-lo,.2)
    prev=None;overhangs=[];islands=[]
    for h in layers:
        section=cut(mesh,hi-h if flip else lo+h)
        assert section.area>0
        if prev is not None:
            unsupported=section.difference(prev.buffer(.2))
            if unsupported.area>.04:
                left,right=0,15
                for _ in range(12):
                    test=(left+right)/2
                    if section.difference(prev.buffer(test)).area>.01:left=test
                    else:right=test
                overhangs.append({"print_height":round(h,2),"area_mm2":round(unsupported.area,2),"reach_to_previous_layer_mm":round(right,2)})
            parts=section.geoms if section.geom_type=="MultiPolygon" else [section]
            for a in parts:
                if a.area>.04 and a.intersection(prev.buffer(.2)).area<.001:islands.append(round(h,2))
        prev=section
    return {"sampled_layers":len(layers),"first_section_area_mm2":round(cut(mesh,hi-.097 if flip else lo+.097).area,2),"detached_island_layers":islands,"overhangs":overhangs}
base,cover=[trimesh.load_mesh(here/f) for f in ["spacer-tray.stl","flat-cover.stl"]]
assert all(m.is_watertight and m.is_volume for m in [base,cover])
assert np.allclose(base.bounds[0],[-17.5,-17.5,0]) and np.allclose(cover.bounds[1],[17.5,17.5,15.8],atol=.002)
for x,y in variable("led_xy"):
    assert cut(cover,15.70).intersection(Point(x,y).buffer(.72)).area<.001
    assert cut(cover,15.70).intersection(Point(x,y).buffer(1).difference(Point(x,y).buffer(.80))).area>.98*math.pi*(1-.8**2)
for x in [-7,7]:
    probe=box(x-1.98,-17.45,x+1.98,-16.05)
    assert cut(base,8.40).intersection(probe).area>.995*probe.area
    assert cut(cover,8.40).intersection(probe).area<.001
assert cut(base,8.40).covers(Point(-16.7,10)) and not cut(cover,8.40).covers(Point(-16.7,10))
assert not cut(cover,8.55).covers(Point(-16.7,mid("D_PWR",1)))
assert cut(cover,8.55).covers(Point(-16.7,mid("D_STATUS",1)))
def blockers(n):
    x,y=mid(n,0),mid(n,1);z=bounds[n][2][1]-.03
    return [k for k,(a,b,c) in bounds.items() if k!=n and a[0]<x and a[1]>-16 and b[0]<y<b[1] and c[0]<z<c[1]]
assert blockers("D_PWR")==[] and "U_PD" in blockers("D_STATUS")
# Ray/triangle intersections on the fitted supplier OBJ faces in the assembled frame.
triangles=trimesh.load_mesh(here/"electronics.stl").triangles
def ray_hits(origin,direction,limit):
    p=triangles[:,0];e=triangles[:,1]-p;f=triangles[:,2]-p
    cross=np.cross(direction,f);det=(e*cross).sum(1);valid=abs(det)>1e-9
    inv=np.divide(1,det,out=np.zeros_like(det),where=valid)
    offset=np.array(origin)-p;u=(offset*cross).sum(1)*inv;q=np.cross(offset,e)
    v=(q*direction).sum(1)*inv;distance=(f*q).sum(1)*inv
    hit=valid&(u>=0)&(v>=0)&(u+v<=1)&(distance>.001)&(distance<limit)
    return np.round(np.sort(distance[hit]),4).tolist()
optics={}
for n in leds:
    x,y,z=bounds[n]
    origin=[x[0]-.005,sum(y)/2,z[1]-.03]
    optics[n]={"side_hits_mm":ray_hits(origin,[-1,0,0],origin[0]+16),
               "roof_hits_mm":ray_hits([sum(x)/2,sum(y)/2,z[1]+.005],[0,0,1],15.8-z[1])}
assert not optics["D_PWR"]["side_hits_mm"] and abs(optics["D_STATUS"]["side_hits_mm"][0]-1.0964)<.002
assert not any(o["roof_hits_mm"] for o in optics.values())
section= cut(cover,15.798)
result={"outside_mm":[35,35,15.8],"seam_at_pcb_top_z":7.9,"nominal_seam_gap":.2,"key_engagement_mm":.8,
        "supplier_triangle_led_rays":optics,"roof_thickness":1.6,"crown_area_mm2":round(section.area,2),"roof_gap_over_C_BULK":round(14.2-bounds["C_BULK"][2][1],3),
        "led_positions":dict(zip(leds,variable("led_xy"))),"led_side_ray_obstructions":{n:blockers(n) for n in leds},
        "long_head_below_crown_mm":.35,"short_head_to_pcb_underside_mm":1.8,"two_plug_gaps_mm":[3.1,2.4],
        "usb_center_web_nose_mm":1.0,"usb_center_web_backing_mm":2.7,"jst_lower_ligament_to_local_seam_mm":1.1,
        "tray_floor_down":print_screen(base,False),"cover_crown_down":print_screen(cover,True)}
(here/"flat-checks.json").write_text(json.dumps(result,indent=2)+'\n')
print({k:v for k,v in result.items() if k not in ["tray_floor_down","cover_crown_down"]})
for k in ["tray_floor_down","cover_crown_down"]:print(k,result[k])
