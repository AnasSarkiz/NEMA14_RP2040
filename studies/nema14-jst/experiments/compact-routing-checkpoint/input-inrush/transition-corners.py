"""Live PD contract transition, comparing a ballast on the logic branch only.
Exact linear source/rail KCL, constant input current challenge. This excludes
package inductance, the switch control-loop dynamics, buck switching and TVS.
"""
from itertools import product
import numpy as np
from scipy.integrate import solve_ivp

def run(v0,v1,tr,rs,load,c,ballast,limit):
    # VBUS raw bypass remains on the connector side of the ballast.
    raw_c=1.2e-6
    path=.045+ballast
    def evaluate(t,y):
        voltage=v0+(v1-v0)*min(1,t/tr)
        supply=(voltage-y[0])/rs
        feed=np.clip((y[0]-.030-y[1])/path,0,limit)
        return supply,feed
    before_raw=v0-rs*load
    before_buck=before_raw-.030-path*load
    initial=[before_raw,before_buck]
    def ode(t,y):
        supply,feed=evaluate(t,y)
        return [(supply-feed)/raw_c,(feed-load)/c]
    end=tr+max(2e-4,6*c*(path+rs))
    ts=np.unique(np.r_[np.linspace(0,tr,65),np.linspace(tr,end,65)])
    sol=solve_ivp(ode,(0,end),initial,method='LSODA',rtol=1e-7,atol=1e-8,t_eval=ts)
    assert sol.success and np.isfinite(sol.y).all()
    peak=max(evaluate(t,y)[0] for t,y in zip(ts,sol.y.T))
    return peak,before_buck

for ballast in (0,1.5):
    for limit in (.575,20.):
        for tr in (50e-6,.35e-3,1e-3,10e-3):
            results=[]
            for rs,load,c,v0,v1 in product((.05,.25),(.05,.15,.30),(8e-6,12e-6),(4.45,5.25),(14.25,15.75)):
                for r in ((ballast*.99,ballast*1.01) if ballast else (0.,)):
                    peak,floor=run(v0,v1,tr,rs,load,c,r,limit)
                    results.append((peak,floor))
            print(f"R={ballast:.1f} limiter={limit:.3f} rise={1000*tr:.3f}ms "
                  f"peak={max(v[0] for v in results):.3f}A cold-rail={min(v[1] for v in results):.3f}V")
