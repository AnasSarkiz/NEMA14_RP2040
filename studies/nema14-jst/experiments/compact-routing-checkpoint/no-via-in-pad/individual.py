"""Independent top-side component poses on a 0.25 mm grid, retaining other parts."""
import argparse
import json
import runpy
from pathlib import Path

import numpy as np
from shapely import box, intersects
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--relocate-bulk",action="store_true")
    parser.add_argument("--expand",type=float,default=0.,help="Hypothetical increase in full width and height, mm")
    parser.add_argument("--local-radius",type=float,default=3.5)
    parser.add_argument("--small-buzzer", action="store_true")
    args = parser.parse_args()
    board=json.loads(args.board.read_bytes())
    courts=runpy.run_path(str(Path(__file__).resolve().parents[1]/"input-inrush"/"fit.py"))["courts"](board)
    sources={e["source_component_id"]:e["name"] for e in board if e["type"]=="source_component"}
    parts={sources[e["source_component_id"]]:e for e in board if e["type"]=="pcb_component"}
    sequence=["U_DRV","R_SA","R_SB","C_VM","C_CP","C_VCP","C_VREG"]
    if args.relocate_bulk: sequence += ["BZ1","C_BULK"]
    fixed=[g for n,g in courts.items() if n not in sequence]
    fixed += [Point(e["center"]["x"],e["center"]["y"]).buffer(e["radius"])
              for e in board if e["type"]=="pcb_keepout" and e["shape"]=="circle"]
    hard=unary_union(fixed)
    outline=Polygon([(p["x"],p["y"]) for p in next(e["outline"] for e in board if e["type"]=="pcb_board")])
    outline=outline.buffer(args.expand/2,join_style="mitre")
    axis=np.arange(-15.5-args.expand/2,15.51+args.expand/2,.25)

    originals={n:np.array(courts[n].centroid.coords[0]) for n in sequence}
    opts={}
    for n in sequence:
        x0,y0,x1,y1=courts[n].bounds
        xx,yy=np.meshgrid(np.unique(np.r_[axis,originals[n][0]]),np.unique(np.r_[axis,originals[n][1]]))
        w,h=x1-x0,y1-y0
        if n=="BZ1" and args.small_buzzer:
            w,h=6.5,5.0  # Same Sky 6 mm nominal pad span, 4.5 mm max body; 0.25 mm allowance
        candidates=[]
        for angle in ((0,90,180,270) if n=="U_DRV" else (0,90)):
            a,b=(w,h) if angle%180==0 else (h,w)
            gs=box(xx-a/2,yy-b/2,xx+a/2,yy+b/2)
            legal=outline.covers(gs)&~intersects(hard,gs)
            for i in np.flatnonzero(legal):
                candidates.append((xx.flat[i],yy.flat[i],angle,gs.flat[i]))
        opts[n]=candidates
    print("Court-legal candidates per part:", {n:len(v) for n,v in opts.items()})
    # Start with a translated driver or a 90-degree turn at a near-original center.
    drivers=sorted(opts["U_DRV"],key=lambda c:np.linalg.norm(np.array(c[:2])-originals["U_DRV"]))
    attempts=0
    for dx,dy,angle,dg in drivers:
        delta=np.array([dx,dy])-originals["U_DRV"]
        if angle==0 and np.linalg.norm(delta)<.20:continue
        attempts+=1
        local={}
        for n in sequence[1:]:
            rel=originals[n]-originals["U_DRV"]
            for turn in range(angle//90): rel=np.array([-rel[1],rel[0]])
            target=np.array([dx,dy])+rel
            local[n]=sorted([c for c in opts[n] if not c[3].intersects(dg) and
                             (n in ("BZ1","C_BULK") or min(np.linalg.norm(np.array(c[:2])-loc) for loc in (target, originals[n]))<args.local_radius)],
                            key=lambda c:np.linalg.norm(np.array(c[:2])-target))
        def search(chosen,left):
            if not left:return chosen
            name=min(left,key=lambda n:(len(local[n]),n))
            for c in local[name]:
                if any(c[3].intersects(q[3]) for q in chosen.values()):continue
                sol=search({**chosen,name:c},left-{name})
                if sol:return sol
        sol=search({"U_DRV":(dx,dy,angle,dg)},set(sequence[1:]))
        if not sol:continue
        poses={}
        for n,(x,y,a,g) in sol.items():
            off=np.array([parts[n]["center"][axis] for axis in ("x","y")])-originals[n]
            for turn in range(a//90): off=np.array([-off[1],off[0]])
            poses[n]={"pcbX":round(float(x+off[0]),6),"pcbY":round(float(y+off[1]),6),
                      "pcbRotation":int(parts[n]["rotation"]+a)%360}
        args.output.write_text(json.dumps(poses,indent=2,sort_keys=True)+"\n")
        print("Driver poses tested:",attempts,"minimum fixed clearance:",
              round(min(c[3].distance(hard) for c in sol.values()),5))
        print(poses);return
    raise SystemExit(f"No solution in {attempts} driver poses")

if __name__=="__main__":main()
