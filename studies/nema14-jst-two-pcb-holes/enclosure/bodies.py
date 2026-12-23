"""Part bodies of the ordered board (v0.1.29) from the manufacturers' 3D models: xy box and height above the board top, mm.  -> bodies.json
Two parts have no model of the exact part number: C_BULK (O5 x 5.4 can, same size as EEEFT1V470AR; 5.8 used) and L_BUCK (FNR4018 = 4 x 4 x 1.8, SRN4018 model)."""
import json, glob, os, trimesh
H = os.path.dirname(os.path.abspath(__file__)); c = json.load(open(H + '/board-v0.1.29.circuit.json')); R = '/home/claude/'
S = {e['source_component_id']: e for e in c if e['type'] == 'source_component'}
def ext(n):
    for r in (R + 'NEMA14_RP2040/imports/supplier/', R + 'NEMA14_RP2040_V2/imports/supplier/'):
        f = glob.glob(f'{r}{n}/{n}.obj')
        if f: return trimesh.load(f[0], force='mesh').extents
    raise KeyError(n)
M = dict(U_PD='CH224A', U_MCU='RP2040', U_FLASH='GD25Q16EEIGR', Y_MCU='ABM8_272_T3', U_BUCK='AP63203WU_7', L_BUCK='SRN4018_4R7M', C_BUCK_IN='CL31A106KBHNNNE', C_BUCK_OUT1='CL21A226MAQNNNE',
         C_BUCK_OUT2='CL21A226MAQNNNE', D_PD='B5819W_SL', D_DATA='B5819W_SL', U_DRV='A4988SETTR_T', C_BULK='EEEFT1V470AR', U_ESD='USBLC6_2SC6', D_TVS='SMF18A', BZ1='MLT_5020', D_STATUS='LTST_C19HE1WT',
         D_BUZZER='B5819WS', D_PWR='XL_1608SURC_06', R_SA='SR731JTTDR240F', R_SB='SR731JTTDR240F')
MAXH = dict(C_BULK=5.8, C_BUCK_IN=1.8, C_BUCK_OUT1=1.45, C_BUCK_OUT2=1.45, L_BUCK=1.9, BZ1=2.1, U_PD=1.75, D_TVS=1.47, U_BUCK=1.0, U_ESD=1.65)   # datasheet maximum where it is above the model
out = {}
for e in c:
    if e['type'] != 'pcb_component' or e['layer'] != 'top' or e.get('do_not_place') and not S[e['source_component_id']]['name'].startswith('C_ENC'): continue
    n = S[e['source_component_id']]['name']; x, y = e['center']['x'], e['center']['y']; w, h = e['width'], e['height']
    if n in ('J_PD', 'J_DATA'): b = [x - 4.47, y - 3.03, x + 4.47, y + 4.87]; z = 3.25                       # TYPE-C-31-M-12, located by its shield legs
    elif n == 'J_MOTOR': b = [x - 2.5375, y - 3.0, x + 2.4125, y + 3.0]; z = 2.91                            # SM04B-SRSS-TB
    elif n in M:
        a, d, z = ext(M[n])
        if (w > h) != (a > d) and abs(a - d) > 0.3: a, d = d, a
        if n in ('U_PD', 'U_BUCK', 'U_ESD', 'U_FLASH'):                                                     # leads run along the longer pad span
            a, d = sorted((a, d)) if h > w else sorted((a, d))[::-1]
        b = [x - a / 2, y - d / 2, x + a / 2, y + d / 2]; z = max(z, MAXH.get(n, 0))
    else: b = [x - w / 2, y - h / 2, x + w / 2, y + h / 2]; z = 0.95 if max(w, h) > 2 else 0.6               # 0603 / 0402 / DFN1006: pad outline
    out[n] = {'xy': [round(q, 3) for q in b], 'h': round(float(z), 2)}
json.dump(out, open(H + '/bodies.json', 'w'), indent=0); print(len(out), 'parts')
for n, v in sorted(out.items(), key=lambda t: -t[1]['h'])[:24]: print(n, v)
print('outside the board:', {n: v['xy'] for n, v in out.items() if max(abs(q) for q in v['xy']) > 15.7})
