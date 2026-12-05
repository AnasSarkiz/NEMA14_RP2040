"""Closed-case continuous translation tests; all inputs and results are in mm."""
from pathlib import Path
import json, math, platform, shutil, subprocess, tempfile
import numpy as np
import manifold3d as md
import trimesh
from shapely import symmetric_difference_all
from shapely.geometry import LineString, Polygon

folder = Path(__file__).resolve().parent
def read(name):
    return json.loads((folder/name).read_text())
def solid(mesh):
    m = md.Manifold(md.Mesh(np.ascontiguousarray(mesh.vertices, dtype=np.float32),
                            np.ascontiguousarray(mesh.faces, dtype=np.uint32)))
    assert m.status() == md.Error.NoError and m.volume() > 0
    return m
def box(x0,x1,y0,y1,z0,z1):
    return md.Manifold.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def union(parts):
    return md.Manifold.batch_boolean(list(parts),md.OpType.Add)
def volume(a,b):
    return round(max(0,(a^b).volume()),6)
def expect_clear(label,a,b):
    v=volume(a,b)
    assert v==0,(label,v)
    return v
def from_native(element):
    polygons=element['model_jscad']['shape']['polygons']
    pts=np.array([p['vertices'] for p in polygons]).reshape(-1,3)
    pts[:,2]+=7.1
    return solid(trimesh.Trimesh(vertices=pts,faces=np.arange(len(pts)).reshape(-1,3)))
native={x['cad_component_id'][19:-4]:from_native(x) for x in read('assembly.circuit.json')
        if x.get('cad_component_id','').startswith('compact_mechanical_')}
fixture=union(native[k] for k in ('base','lid','receiver','short','long','sleeves'))
motor=union([native['motor-frame'],native['motor-shaft']])
leads=union(native[k] for k in ('lead-a-plus','lead-a-minus','lead-b-plus','lead-b-minus'))
case=fixture+motor
assert abs(fixture.min_gap(motor,2)-1)<.002
assert np.allclose(native['motor-shaft'].bounding_box(),[-2.5,-2.5,-58.2,2.5,2.5,-34.2],atol=.002)
assert np.allclose(native['motor-frame'].bounding_box(),[-17.6,-17.6,-36.2,17.6,17.6,-6],atol=.002)
# At each mounting position the shaft face has a bore and the rear stays solid.
frame=native['motor-frame']
for x in (-13,13):
    for y in (-13,13):
        assert volume(box(x-.25,x+.25,y-.25,y+.25,-34.1,-30.3),frame)==0
        assert abs(volume(box(x-.25,x+.25,y-.25,y+.25,-6.5,-6.1),frame)-.1)<1e-5
bounds=read('fitted-bounds.json')
X=[sum(bounds[k][0])/2 for k in ('J_PD','J_DATA')]
# The reviewed plug has a 6.65 mm metal pilot in front of its shoulder.
# Include every shoulder position from the deeper preview pose through the
# supplier shell face, then extend by the requested withdrawal distance.
mouth=native['usb-pd'].bounding_box()[1]+6.65
assert abs(native['usb-data'].bounding_box()[1]+6.65-mouth)<1e-5
shell_front=bounds['J_PD'][1][1]
assert abs(shell_front-bounds['J_DATA'][1][1])<1e-5
seat_range=shell_front-mouth
assert 0 <= seat_range < 1
z=9.5
pitch=X[1]-X[0]
assert math.isclose(pitch,15.1,abs_tol=.00001)
cables={'36902':(12.7,7.3,30.8,4.8,48),'36903':(13.0,7.75,41,5.4,27),
        'control':(12.7,7.8,41,5.4,48)}
def usb(x,cable,stroke,loc,extra_grip=False):
    stroke += seat_range
    # The cable prism contains any straight/upward planar bend within the example routing limit.
    w,h,d,od,r=cable
    a=(w+.1)/2+loc; b=(h+.1)/2+loc
    y0=mouth-.1-loc
    parts=[box(x-a,x+a,y0,mouth+d+stroke+loc,z-b,z+b),
           box(x-4.14-loc,x+4.14+loc,y0-6.75,mouth+stroke+loc,z-1.215-loc,z+1.215+loc),
           box(x-od/2-loc,x+od/2+loc,mouth+d-6.75-loc,mouth+d+r+od/2+stroke+loc,z-od/2-loc,z+r+20+od/2+loc)]
    if extra_grip:
        # Finger purchase across each plug's broad top/bottom, outside the wall.
        for s in (-1,1):
            plane=z+s*(h+.1)/2
            parts.append(box(x-6-loc,x+6+loc,mouth+6-loc,mouth+18+stroke+loc,
                             plane+(0 if s>0 else -5)-loc,plane+(5 if s>0 else 0)+loc))
    return union(parts)
mac=Path('/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
exe=['arch','-x86_64',str(mac)] if platform.system()=='Darwin' and mac.exists() else [shutil.which('openscad') or 'openscad']
with tempfile.TemporaryDirectory() as tmp:
    def export(mode):
        dest=Path(tmp)/(mode+'.stl')
        subprocess.run([*exe,'--export-format','binstl','-D','mode='+json.dumps(mode),'-o',str(dest),str(folder/'assembly.scad')],check=True,capture_output=True)
        return solid(trimesh.load_mesh(dest))
    jst=union([export('housing-travel'),export('tool-travel')])
    results={'motor_housing_harness_tool_vs_fastened_shell':expect_clear('jst',jst,case)}
    results['installed_leads_vs_enclosure_and_screws']=expect_clear('installed harness',leads,fixture)
    # At the panel alone apply .30 assembled offset and .15 cut-edge loss to the grown part.
    shell_band=box(15.99,17.51,-11,3,5,14)
    jst_panel=union([box(11.58,27.49,-7.05,-.95,7.5,11.4),
                     box(14.9,43,-7.9,-.1,8.35,10.55)]) ^ shell_band
    results['grown_motor_housing_and_open_tips_vs_panel']=expect_clear('grown JST',jst_panel,case)
    for name,cable in cables.items():
        for i,label in enumerate(['J_PD','J_DATA']):
            moving=usb(X[i],cable,12,.45,True)
            results[name+' '+label+' approach/seating/removal vs shell,hardware,fixture']=expect_clear(label,moving,case+leads)
            other_parts=[box(*b[0],*b[1],*b[2]) for n,b in bounds.items() if n!=label]
            other_parts.append(box(-15.7,15.7,-15.7,15.7,6.3,7.9))
            results[name+' '+label+' vs board/neighbors']=expect_clear(label+' PCB',usb(X[i],cable,12,.1,True),union(other_parts))
            results[name+' '+label+' vs moving JST/tool']=expect_clear(label+' JST',moving,jst)
    for name_a,name_b in [('control','control'),('36902','36903'),('36903','36902'),('36903','36903')]:
        for sa,sb in [(0,0),(12,0),(0,12),(12,12)]:
            name=f'{name_a}+{name_b} PD {sa} / DATA {sb}'
            results[name]=expect_clear(name,usb(X[0],cables[name_a],sa,.1,True),usb(X[1],cables[name_b],sb,.1,True))
    # A deliberately oversize 14 x 9 body must hit the actual cover.
    reject=volume(usb(X[0],(14,9,41,5.4,27),12,.45),case)
    assert reject>.1,reject
def bounds_at(z0,y0,x0,x1):
    sec=symmetric_difference_all([Polygon(p) for p in (native['base']+native['lid']).slice(z0).to_polygons()])
    return round(sec.intersection(LineString([(x0,y0),(x1,y0)])).length,3)
sections={'center_web_nose':bounds_at(9.5,16.7,1,4.5),'center_web_backing':bounds_at(9.5,15.2,1,4.5),
          'outer_end_ligament_at_shoulder':bounds_at(9.5,16.7,17.0,17.5),
          'outer_return_at_Y15.2_X15_to_17.5':bounds_at(9.5,15.2,15.0,17.5)}
assert abs(sections['center_web_nose']-1)<.002 and abs(sections['center_web_backing']-2.7)<.002
assert sections['outer_end_ligament_at_shoulder']==0 and sections['outer_return_at_Y15.2_X15_to_17.5']>1
# Probe actual vertical rails on the DATA panel: X13.8, Y16.5, away from the corner chamfer.
def rail_length(z0,z1):
    section=(native['base']+native['lid']).rotate((90,0,0)).slice(16.5)
    plane=symmetric_difference_all([Polygon(p) for p in section.to_polygons()])
    # Rotating +90 about X maps original z to negative planar y.
    line=LineString([(13.8,-z0),(13.8,-z1)])
    return round(plane.intersection(line).length,3)
sections['upper_rail_X13.8_Y16.5']=rail_length(14.05,16)
sections['lower_rail_X13.8_Y16.5']=rail_length(0,4.95)
assert sections['upper_rail_X13.8_Y16.5']>1.65 and sections['lower_rail_X13.8_Y16.5']>4.8
def rounded_margin(y,z,w,h,r):
    a=abs(y)-w/2+r;b=abs(z)-h/2+r
    return round(r-min(max(a,b),0)-math.hypot(max(a,0),max(b,0)),4)
out={'units':'mm; intersection volumes in mm^3','intersections':results,'oversize_negative_control_mm3':reject,
     'measured_shell_sections':sections,
     'USB_preview_shoulder_y':round(mouth,4),'USB_native_shell_front_y':round(shell_front,4),
     'USB_extra_seating_range_screened':round(seat_range,4),
     'former_JST_under_original_budget':rounded_margin(2.7,1.6,5.6,3.4,.2),
     'former_JST_under_expanded_budget':rounded_margin(2.9,1.8,5.5,3.3,.2),
     'next_smaller_6.4x4.2_under_expanded_budget':rounded_margin(2.9,1.8,6.1,3.9,.2),
     'current_JST_housing':rounded_margin(2.9,1.8,6.2,4,.2),'current_JST_open_tips':rounded_margin(3.75,.95,7.8,2.2,.15),
     'USB_dimensions_WHD_cableOD_R':cables,'USB_min_gaps':{
         a+'+'+b:round(pitch-.2-(cables[a][0]+cables[b][0]+.2)/2,3)
         for a,b in [('control','control'),('36902','36903'),('36903','36903')]},
     'USB_each_side_clearance':{k:round((14.1-w-.1)/2-.45,3) for k,(w,h,d,od,r) in cables.items()},
     'USB_each_vertical_clearance':{k:round((9.1-h-.1)/2-.45,3) for k,(w,h,d,od,r) in cables.items()},
     'USB_shoulder_axial_reserve':.2,'USB_shoulder_bare_PCB_gap':round(mouth-.2-15.7,4),
     'finger_proxy_lowest_z_over_external_bench_plane':round(z-(7.8+.1)/2-5-.45,3)}
(folder/'reach-checks.json').write_text(json.dumps(out,indent=2)+'\n')
print(len(results),'empty continuous sweep intersections;',sections,'; rejected volume',reject)
