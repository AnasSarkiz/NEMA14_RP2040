"""Test source sequences with a turn-on-only slew model and the real OR topology."""
import argparse
import re
from pathlib import Path
import subprocess
import tempfile

# Each row (ms, DATA V, PD V, asserted PG). All initial conditions are discharged.
# Plateau spacing includes the 165 ms nominal VM start. 0.05 ms source transitions.
cases = {
    'data-first': [(0,0,0,0),(1,5,0,0),(90,5,5,1),(100,5,15,0),(110,5,15,1),
                   (320,5,0,0),(600,0,0,0)],
    'power-first':[(0,0,0,0),(1,0,5,1),(10,0,15,0),(20,0,15,1),
                   (230,5,15,1),(310,0,15,1),(360,0,0,0)],
    'negotiation-fault':[(0,0,0,0),(1,5,5,1),(90,5,15,0),(100,5,15,1),
                         (310,5,5,1),(550,5,0,0),(600,0,0,0)],
}
queries={
 'data-first': [('data_boot','logic',80),('fallback_motor','motor',98),('no_contract','motor',108),
                ('both_logic','logic',315),('both_motor','motor',315),('data_survives','logic',590),('off','logic',890)],
 'power-first':[('fallback_motor','motor',8),('fallback_logic','logic',8),('no_contract','motor',18),
                ('power_logic','logic',225),('both_logic','logic',305),('no_data_logic','logic',350),('off','logic',650)],
 'negotiation-fault':[('fallback_motor','motor',88),('no_contract','motor',98),('both_motor','motor',305),
                      ('decayed_motor','motor',545),('data_survives','logic',590),('off','logic',890)]
}
def waveform(rows,col):
    points=['0 0']; last=0
    for row in rows[1:]:
        time,value=row[0],row[col]
        points.extend([f'{time}m {last}',f'{time+.05}m {value}'])
        last=value
    return 'PWL('+ ' '.join(points)+')'

def run(name,rows,load,dual=False,low=5.,clip=True):
    rows=[(t, low if d==5 else d, low if p==5 else p, pg) for t,d,p,pg in rows]
    query=list(queries[name])
    if dual and name=='power-first':
        # Allow a discharged logic stage to finish soft start before negotiation.
        rows=[(t+20 if t>=10 else t,d,p,g) for t,d,p,g in rows]
        query=[(key,rail,tm+20 if tm>8 else 27) for key,rail,tm in query]
    # A charged ramp capacitor stays charged after power-up. No slewing is imposed on a live input step.
    lines=['NEMA14 JST two source paths, engineering model',
           '.options method=gear reltol=.001', 'Vdata datapin 0 '+waveform(rows,1),
           'Vpd pdpin 0 '+waveform(rows,2),'Vpg good 0 '+waveform(rows,3),
           'Rd datapin data .15','Rp pdpin pd .15','Cpd pd 0 1.2u','Cdata data 0 .24u',
           'Bd d_en 0 V=ternary_fcn(v(data)>3.7,1,0)',
           'Bm m_en 0 V=ternary_fcn((v(pd)>13.5)&&(v(pd)<17.5)&&(v(good)>.5),1,0)',
           '.model ortype D(Is=1u N=1.13 Rs=.06)',
           'Ddata dout logic ortype','Dpd motor logic ortype',
           'Cmotor motor 0 56.52u','Clogic logic 0 12u',
           f'Rlogic logic 0 {load}','Rmotor motor 0 1k','Rdata dout 0 1Meg','Cpar dout 0 1n']
    stages=[('d','data','dout',.5),('m','pd','motor',1.)]
    if dual:
        lines=[line for line in lines if not line.startswith(('Ddata ','Dpd ','Rdata ','Cpar '))]
        lines += ['Bb b_en 0 V=ternary_fcn(v(pd)>3.7,1,0)']
        stages=[('d','data','logic',.575),('b','pd','logic',.575),('m','pd','motor',1.)]
    for tag,inp,out,lim in stages:
        slew=425.5 if dual and tag!='m' else 90.91
        drop='.030' if dual else '0'
        resistance='.045' if dual else '.04'
        if not clip and tag=='b': lim=20.
        # ~0.091 V/ms on a fresh enable. Reset when disabled. Cap current and constant series R are illustrative.
        lines += [f'C{tag}r {tag}r 0 1u',
                  f'B{tag}r 0 {tag}r I=ternary_fcn(v({tag}_en)>.5,min({slew}u,max(0,20-v({tag}r))*1m),-v({tag}r)/20)',
                  f'B{tag}pass {inp} {out} I=ternary_fcn(v({tag}_en)>.5,min({lim},max(0,(min(v({inp}),v({tag}r))-{drop}-v({out}))/{resistance})),0)']
    if dual:
        rise={'power-first':30,'data-first':100,'negotiation-fault':90}[name]
        lines += [f'.meas tran pd_step_peak MIN i(Vpd) FROM={rise}m TO={rise+2}m']
    for label,rail,tm in query:
        lines.append(f'.meas tran {label} FIND v({rail}) AT={tm}m')
    if name=='data-first':
        lines += ['.meas tran negotiate_peak MIN i(Vpd) FROM=110.1m TO=310m',
                  '.meas tran unplug_peak MAX i(Vpd) FROM=321m TO=550m',
                  '.meas tran handover_floor MIN v(logic) FROM=315m TO=590m']
    if name=='power-first': lines += ['.meas tran absent_data_peak MAX i(Vdata) FROM=22m TO=220m']
    lines+=['.tran 20u 900m','.end']
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/'case.cir';path.write_text('\n'.join(lines)+'\n')
        result=subprocess.run(['ngspice','-b',path],text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        log=result.stdout
        if result.returncode: raise RuntimeError(log[-5000:])
    measures={k:float(v) for k,v in re.findall(r'^([a-z_]+)\s+=\s*([-+0-9.e]+)',log,re.M)}
    for label,rail,tm in query:
        val=measures[label]
        if label=='fallback_logic' and dual: assert val>3.8,(label,val)
        elif label in ('data_boot','data_survives'): assert 3.8<val<5.1,(label,val)
        elif label in ('power_logic','both_logic','no_data_logic','both_motor'): assert val>14,(label,val)
        elif label in ('fallback_motor','fallback_logic','no_contract','off'): assert val<.8,(label,val)
        elif label=='decayed_motor': assert val<1,(label,val)
    if 'handover_floor' in measures: assert measures['handover_floor']>3.8,measures
    print(name,load,low,clip,measures)

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dual-feed',action='store_true')
    dual=parser.parse_args().dual_feed
    for case, rows in cases.items():
        for resistance in ((45,150,1000) if dual else (150,1000)):
            for voltage in ((4.45,5.) if dual else (5.,)):
                run(case,rows,resistance,dual,voltage)
    if dual: run('power-first',cases['power-first'],45,True,4.45,False)
