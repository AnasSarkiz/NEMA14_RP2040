"""Fills RunFrame's "System" and "Drawing" tabs of both builds, and puts the printed case round the board on the main build.
usage: sheets.py <built enclosure circuit.json> <pure board circuit.json> <output board json>
Same method as NEMA14_CH32X035/tools/native_diagrams.py. The pure board file is never changed: Gerbers, BOM and CPL belong to it.
Case frame used for all measurements: board X/Y (USB-C side = +Y), Z = 0 at the motor's front face. Millimetres."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/..'); import case as C
VER = json.load(open(H + '/../../publish/package.json'))['version']; enc_path, board_path, out_path = sys.argv[1:4]
L, O, TOP, ZB, ZT, WT, SH = C.MOTOR_L, C.O, C.TOP, C.ZB, C.ZT, C.WT, 24.0
B, PC_Z = 15.7, L + ZB + 0.8                                   # half board, board centre plane
TL, TS = L + C.SEAT - C.BOLT_L, L + C.SEAT2 - C.SHORT_L        # long and short bolt tips
XD, XP = C.XS; MOUTH = 16.19                                   # DATA and POWER port centres; mouth line from the connector's own 3D model on its slots
LONG, SHORT = ['LONG1', 'LONG2'], ['SHORT1', 'SHORT2']

class Sheets:
    """s = -1: world is the case frame turned 180 deg about Z (enclosure build). s = 1: same directions (board build)."""
    def __init__(self, s, z0, total): self.s, self.z0, self.total, self.out, self.n, self.k = s, z0, total, [], -1, 0
    def id(self, t): self.k += 1; return f'{t}_{self.k}'
    def add(self, t, **k): e = {'type': t, t + '_id': self.id(t), **k}; self.out.append(e); return e
    def stage(self, name, title, src, boards=()):
        return self.add('drawing_assembly_stage', name=name, display_name=title, source_component_ids=list(src), **({'pcb_board_ids': list(boards)} if boards else {}))['drawing_assembly_stage_id']
    def page(self, name, title):
        self.n += 1; p = self.add('drawing_page', name=name, display_name=f'{self.n + 1} {title}', width=420, height=297, page_size='iso_a3', orientation='landscape'); self.pid = p['drawing_page_id']
        self.add('drawing_page_title_block', drawing_page_id=self.pid, title=title, identification_number='NEMA14 JST (RP2040)', revision_index='v' + VER, creator='AnasSarkiz', sheet_number=self.n + 1, number_of_sheets=self.total)
    def notes(self, x, y, lines, size=3.4, step=7):
        for j, t in enumerate(lines): self.add('drawing_page_note', drawing_page_id=self.pid, text=t, font_size=size + 0.6 if j == 0 else size, position={'x': x, 'y': y - step * j})
    def view(self, name, title, side, stage, cx, cy, w, h, scale, mid, section=None):
        """side: top, bottom, usb, away, cable. mid: case-frame point (x, y, z) at the view's centre. section: (axis, offset, keep) in the case frame."""
        s = self.s; d = {'top': 'z_positive', 'bottom': 'z_negative', 'usb': 'y_positive' if s > 0 else 'y_negative', 'away': 'y_negative' if s > 0 else 'y_positive', 'cable': 'x_positive' if s > 0 else 'x_negative'}[side]
        sec = {}
        if section:
            ax, off, keep = section
            if s < 0 and ax in 'xy': off, keep = -off, {'less': 'greater', 'greater': 'less'}[keep]
            sec = {'section': {'axis': ax, 'offset': off + (self.z0 if ax == 'z' else 0), 'keep_side': keep, 'hatch_spacing': 1.2}}
        v = self.add('drawing_part_view', drawing_page_id=self.pid, name=name, display_name=title, direction=d, center={'x': cx, 'y': cy}, width=w, height=h, scale=scale, show_hidden_edges=False, drawing_assembly_stage_id=stage, **sec)
        self.vid = v['drawing_part_view_id']
        P = {'top': lambda x, y, z: (s * x, s * y), 'bottom': lambda x, y, z: (-s * x, s * y), 'usb': lambda x, y, z: (-x, z), 'away': lambda x, y, z: (x, z), 'cable': lambda x, y, z: (y, z)}[side]
        a = P(*mid); self.m = lambda x=0, y=0, z=0: (cx + scale * (P(x, y, z)[0] - a[0]), cy + scale * (P(x, y, z)[1] - a[1])); self.scale = scale
    def dim(self, a, b, text, off, axis):
        """a, b: case-frame points as dicts; off: distance in paper mm from the outermost of the two points (sign = side)"""
        a, b = self.m(**a), self.m(**b); i = 1 if axis == 'x' else 0; at = (max if off > 0 else min)(a[i], b[i]) + off
        if a[1 - i] > b[1 - i]: a, b = b, a
        q = lambda p: {'x': round(p[0], 4), 'y': round(p[1], 4)}
        self.add('drawing_dimension_line', drawing_part_view_id=self.vid, start=q((a[0], at) if axis == 'x' else (at, a[1])), end=q((b[0], at) if axis == 'x' else (at, b[1])), text=text, edge_ref_start=q(a), edge_ref_end=q(b))
    def label(self, text, at, src, x, y):
        w = (self.s * at[0], self.s * at[1], at[2] + self.z0); self.add('drawing_part_label', drawing_part_view_id=self.vid, text=text, anchor=dict(zip('xyz', w)), source_component_ids=[src], label_position={'x': round(x, 3), 'y': round(y, 3)})

def case_sheets(S, ids, pcba, boards):
    """ids: names -> source_component_id. pcba: source ids of the board's parts. boards: pcb_board ids (main build)"""
    lo, sh = [ids[n] for n in LONG], [ids[n] for n in SHORT]; M, SP, LI = ids['MOTOR'], ids['SPACER'], ids['LID']
    z = lambda src, dz, brd=False: {'source_component_ids': list(src), **({'pcb_board_ids': list(boards)} if brd and boards else {}), 'translation': {'x': 0, 'y': 0, 'z': dz}}
    fitted = S.stage('fitted', 'Fitted to the motor', [M, SP, *sh, *pcba, LI, *lo], boards); base, lid = S.stage('spacer', 'Printed spacer', [SP]), S.stage('lid', 'Printed lid', [LI])
    k = 2.4; mid = (0, 0, (L + TOP - SH) / 2); u = S.s
    S.page('assembly', 'Assembly drawing')
    S.view('usb_side', 'USB side', 'usb', fitted, -140, 30, 110, 190, k, mid)
    S.dim(dict(x=-O, z=L + TOP), dict(x=O, z=L + TOP), '35.0', 9, 'x'); S.dim(dict(x=O, z=0), dict(x=O, z=L), f'{L} max', -10, 'y'); S.dim(dict(x=O, z=L), dict(x=O, z=L + TOP), f'{TOP:.1f}', -10, 'y')
    S.dim(dict(x=O, z=0), dict(x=O, z=L + TOP), f'{L + TOP:.1f}', -20, 'y'); S.dim(dict(x=-2.5, z=-SH), dict(x=-11, z=0), '24', 9, 'y')
    S.view('section_bolts', 'Section: long bolt left, short bolt right', 'usb', fitted, -20, 30, 110, 190, k, mid, ('y', -13.0, 'less'))
    S.dim(dict(x=14.5, z=TL), dict(x=O, z=L + C.SEAT), f'M3 x {C.BOLT_L:.0f}', -9, 'y'); S.dim(dict(x=-14.5, z=TS), dict(x=-O, z=L + C.SEAT2), f'M3 x {C.SHORT_L:.0f}', 9, 'y'); S.dim(dict(x=13, z=0), dict(x=-13, z=0), '26.0', -9, 'x')
    S.view('above', 'From above', 'top', fitted, 120, 75, 120, 100, k, (0, 0, 0))
    S.dim(dict(x=-O, y=u * O), dict(x=O, y=u * O), '35.0', 8, 'x'); S.dim(dict(x=u * O, y=-O), dict(x=u * O, y=O), '35.0', 9, 'y')
    S.notes(50, 5, ['KEY DIMENSIONS (mm)', f'Case 35.0 x 35.0, {TOP:.1f} tall. Motor body {L} max.', 'Board 31.4 x 31.4 x 1.6, square corners, hidden inside the spacer.', 'USB-C centres 12.85 apart, mouths 1.3 behind the case face.',
        f'2 long bolts M3 x {C.BOLT_L:.0f} socket head: lid + board + spacer + motor.', f'2 short bolts M3 x {C.SHORT_L:.0f} BUTTON head (ISO 7380): spacer + motor.', 'A tall head leaves only 0.2 under a USB-C solder joint.', f'Case corners {C.MCH} x 45 deg, like the motor, soft ends r {C.EDGE_R}.', f'Lid rim {C.SEAM:.1f} above the spacer.', 'Keep front mounting screws under 3.4 deep.'])
    S.page('exploded', 'Exploded view')
    S.add('drawing_explosion_view', drawing_page_id=S.pid, name='exploded_view', display_name='Order of assembly', direction='isometric', center={'x': -85, 'y': 10}, width=190, height=250, show_hidden_edges=False, drawing_assembly_stage_id=fitted, factor=1, show_trails=True,
          moves=[z([M], 0), z([SP], 14), z(sh, 44), z(pcba, 48, True), z([LI], 74), z(lo, 114)])
    S.notes(35, 110, ['PARTS, TOP TO BOTTOM', f'2 x M3 x {C.BOLT_L:.0f} socket-head bolt (DIN 912), black', '1 x lid, printed (black)', '1 x circuit board, NEMA14 JST', f'2 x M3 x {C.SHORT_L:.0f} button-head bolt (ISO 7380), black', '1 x spacer, printed (black)', '1 x NEMA14 motor, StepperOnline 14HM11-0404S'])
    S.notes(35, 53, ['ALSO NEEDED', '1 x JST-SH 4-pin plug (1.0 mm pitch) for the motor leads', '2.5 and 2.0 mm hex keys, small screwdriver for the motor screws', 'USB-C cable (DATA), USB-C PD charger (POWER)'])
    S.notes(35, 17, ['HOW TO PUT IT TOGETHER', 'Step by step on the next sheet.'])
    S.page('assembly_steps', 'How to assemble')
    steps = [
        ('Motor and spacer', [M, SP], False, [z([M], 0), z([SP], 14)], ['1  MOTOR AND SPACER', 'Motor on its front, shaft down. Take out all 4 rear', 'screws, keep it pressed together. Spacer on top, leads', 'on the LEFT when you look at the USB side.']),
        ('Short bolts', [M, SP, *sh], False, [z([M, SP], 0), z(sh, 32)], ['2  SHORT BOLTS', f'2 x M3 x {C.SHORT_L:.0f} button head in the 2 wide holes.', 'They hold the spacer and the motor together.', 'Their heads must sit below the board ledge.']),
        ('Board', [M, SP, *sh, *pcba], True, [z([M, SP, *sh], 0), z(pcba, 14, True)], ['3  BOARD', 'Load the firmware first: the BOOT pads are', 'underneath. Parts up, USB-Cs over the lowered edge.', 'It drops in without force.']),
        ('Lid', [M, SP, *sh, *pcba, LI], True, [z([M, SP, *sh, *pcba], 0, True), z([LI], 18)], ['4  LID', 'Straight down; 3 tongues go into the spacer. It stops', f'on the board: an even gap of about {C.SEAM:.1f} to the spacer', 'is right. Do not force it.']),
        ('Long bolts', [M, SP, *sh, *pcba, LI, *lo], True, [z([M, SP, *sh, *pcba, LI], 0, True), z(lo, 40)], ['5  LONG BOLTS', f'2 x M3 x {C.BOLT_L:.0f}. Start both by hand, then tighten a', 'little at a time until snug. The shaft must still', 'turn freely.']),
    ]
    for q, (name, src, brd, mv, txt) in enumerate(steps):
        cx, top = -137 + 137 * (q % 3), 142 - 118 * (q // 3); st = S.stage(f'step{q + 1}', name, src, boards if brd else ())
        S.add('drawing_explosion_view', drawing_page_id=S.pid, name=f'step_{q + 1}', display_name=name, direction='isometric', center={'x': cx, 'y': top - 42}, width=125, height=82, show_hidden_edges=False, drawing_assembly_stage_id=st, factor=1, show_trails=True, moves=mv)
        S.notes(cx - 55, top - 95, txt, 3.0, 5.5)
    st = S.stage('step6', 'Motor plug', [M, SP, *sh, *pcba, LI, *lo], boards); cx = 137
    S.view('step_6', 'Motor plug, cable side', 'cable', st, cx, -18, 125, 82, 1.0, (0, 0, (L + TOP - SH) / 2))
    a = S.m(y=C.JST_Y, z=L + ZT + 1.55); S.label('Plug in here', (O, C.JST_Y, L + ZT + 1.55), LI, cx - 56, a[1] + 8); S.label('Motor leads', (O, 0, L - 6.5), M, cx + 26, S.m(z=L - 6.5)[1] - 6)
    S.notes(cx - 55, -71, ['6  MOTOR PLUG', 'Last, with all power off. Plug wires, from the case', 'corner towards the USB-Cs: A+ black, A- green,', 'B+ red, B- blue. Never plug or unplug it with power on.'], 3.0, 5.5)
    S.page('printed_parts', 'Printed parts'); k = 2.2
    S.view('spacer_top', 'Spacer, from above', 'top', base, -150, 72, 100, 100, k, (0, 0, 0))
    S.dim(dict(x=-O, y=u * O), dict(x=O, y=u * O), '35.0', 9, 'x'); S.dim(dict(x=-u * O, y=-O), dict(x=-u * O, y=O), '35.0', -9, 'y'); S.dim(dict(x=-13, y=-u * 13), dict(x=13, y=-u * 13), '26.0', -18, 'x')
    S.view('spacer_usb', 'Spacer, USB side', 'usb', base, -150, -25, 100, 54, k, (0, 0, L + WT / 2)); S.dim(dict(x=O, z=L), dict(x=O, z=L + WT), f'{WT:.1f}', -9, 'y')
    S.view('lid_top', 'Lid, from above', 'top', lid, -40, 72, 100, 100, k, (0, 0, 0)); S.dim(dict(x=-O, y=u * O), dict(x=O, y=u * O), '35.0', 9, 'x'); S.dim(dict(x=-13, y=-u * 13), dict(x=13, y=-u * 13), '26.0', -18, 'x')
    S.view('lid_usb', 'Lid, USB side', 'usb', lid, -40, -25, 100, 54, k, (0, 0, L + (WT - C.TD + TOP) / 2)); S.dim(dict(x=O, z=L + ZT), dict(x=O, z=L + TOP), f'{TOP - ZT:.1f}', -9, 'y'); S.dim(dict(x=XP, z=L + ZT), dict(x=XD, z=L + ZT), '12.85', -9, 'x')
    S.view('lid_below', 'Lid, from below', 'bottom', lid, 70, 72, 100, 100, k, (0, 0, 0))
    S.view('spacer_section', 'Spacer, section through two bolt holes', 'usb', base, 70, -25, 100, 54, k, (0, 0, L + WT / 2), ('y', -13.0, 'less')); S.dim(dict(x=-O, z=L), dict(x=-O, z=L + ZB), f'{ZB}', 9, 'y')
    S.notes(130, 112, ['LID', 'Black. Print upside down.', f'2 bolt pockets, {C.POCKET_D} dia, {TOP - C.SEAT:.1f} deep', f'2 through holes, {C.CLR} dia', f'2 ports, {C.USB_W + 2 * C.PORT_GAP:.2f} wide, r 1.4', f'Motor plug window, {C.JST_W} wide', 'Status LED hole, 1.6 dia', 'No vents: flat top for UV print', '3 tongues, 6.0 x 0.75 x 1.1', 'Side walls 1.5'], 3, 6)
    S.notes(130, 50, ['SPACER', 'Black. Open in the middle.', f'4 through holes, {C.CLR} dia,', f'  2 with head pockets, {2 * C.CB_R:.1f} dia,', f'  floor {C.SEAT2} thick', 'Wall 0.52 at the board tips'], 3, 6)
    S.notes(130, 8, ['PRINTING', '0.6 nozzle, 0.18 layers for the', 'fit test in PLA. PETG or ASA', 'for real use. Files: on GitHub,', 'enclosure/print/'], 3, 6)
    S.notes(-200, -72, ['MATCHES THE MOTOR FACE', f'Outer corners {C.MCH} x 45 deg with soft ends r {C.EDGE_R}, bevels {C.TOP_CH} round the top and {C.POCKET_CH} at the bolt pockets. Other motor: change MCH in enclosure/case.py.', 'Print from the STL or STEP files, not from this sheet.'], 3.2)
    return fitted

NAMES = ['MOTOR', 'SPACER', 'SHORT1', 'SHORT2', 'LID', 'LONG1', 'LONG2']
enc = [e for e in json.load(open(enc_path)) if not e['type'].startswith('drawing_')]; eid = {e['name']: e['source_component_id'] for e in enc if e['type'] == 'source_component'}
S = Sheets(-1, 0.0, 4); case_sheets(S, eid, [eid['PCBA']], []); json.dump(enc + S.out, open(enc_path, 'w'), indent=2); print('enclosure:', S.n + 1, 'sheets')

# ------------------------------------------------------------ main build: the real board inside the case
pure = json.load(open(board_path)); assert not any(e['type'].startswith(('system_block', 'drawing_')) for e in pure)
SC = {e['source_component_id']: e['name'] for e in pure if e['type'] == 'source_component'}; assert not set(NAMES) & set(SC.values())
PC = {SC[e['source_component_id']]: e['pcb_component_id'] for e in pure if e['type'] == 'pcb_component' and e.get('source_component_id') in SC}
extra, ids, cad = [], {}, {}
for n in NAMES:                                                # world here: board centre plane at Z = 0, USB-C side = +Y
    src = next(e for e in enc if e['type'] == 'source_component' and e['name'] == n); c = next(e for e in enc if e['type'] == 'cad_component' and e['source_component_id'] == src['source_component_id'])
    ids[n], cad[n] = 'source_component_enclosure_' + n.lower(), 'cad_component_enclosure_' + n.lower(); p, r = c['position'], c['rotation']; assert r == ({'x': 0, 'y': 180, 'z': 0} if n == 'MOTOR' else {'x': 0, 'y': 0, 'z': 180}), (n, r)
    extra += [{**src, 'source_component_id': ids[n]}, {**c, 'cad_component_id': cad[n], 'source_component_id': ids[n], 'position': {'x': round(-p['x'], 6) + 0.0, 'y': round(-p['y'], 6) + 0.0, 'z': round(p['z'] - PC_Z, 6)}, 'rotation': {'x': 180, 'y': 0, 'z': 0} if n == 'MOTOR' else {'x': 0, 'y': 0, 'z': 0}}]
bcad = [e for e in pure if e['type'] == 'cad_component']; bpcb = [e['pcb_board_id'] for e in pure if e['type'] == 'pcb_board']; bsrc = [e['source_component_id'] for e in bcad]
T = lambda *n: [{'type': 'cad_component', 'cad_component_id': cad[i]} for i in n]
moves = [(T(*LONG), 75), (T('LID'), 25), (T('MOTOR'), -72), (T('SPACER'), -46), (T(*SHORT), -10)]   # the board itself cannot move in the 3D tab, so everything else moves away from it
extra.append({'type': 'cad_explosion_stage', 'cad_explosion_stage_id': 'cad_explosion_stage_0', 'name': 'explode', 'order': 0, 'cad_component_ids': [t['cad_component_id'] for m, _ in moves for t in m], 'cad_reference_surface_ids': []})
extra += [{'type': 'cad_explosion_move', 'cad_explosion_move_id': f'cad_explosion_move_{i}', 'cad_explosion_stage_id': 'cad_explosion_stage_0', 'order': i, 'targets': m, 'translation': {'x': 0, 'y': 0, 'z': dz}} for i, (m, dz) in enumerate(moves)]

PARTS = {'PWR': 'J_PD', 'DATA': 'J_DATA R_CC1 R_CC2 U_ESD C_ESD R_DM R_DP R_USB_DET_H R_USB_DET_L', 'DEBUG': 'TP_3V3 TP_GND TP_SWCLK TP_SWDIO TP_RUN R_RUN', 'BOOT': 'TP_BOOT TP_BOOT_GND R_BOOT',
         'PD': 'U_PD R_PD C_PD R_PG R_PD_CFG R_TEMP_SDA R_TEMP_SCL', 'VBUS': 'D_TVS C_VM', 'BULK': 'C_BULK Q_BULK R_BULK_G D_BULK_Z R_BULK_T D_BULK_CLAMP R_VM_H R_VM_L C_VM_SENSE', 'OR': 'D_PD D_DATA', 'BUCK': 'U_BUCK L_BUCK C_BOOTSTRAP C_BUCK_IN C_BUCK_OUT1 C_BUCK_OUT2 R_FB_TOP R_FB_BOT',
         'MCU': 'U_MCU C_IO1 C_IO10 C_IO22 C_IO33 C_IO42 C_IO49 C_DV23 C_DV50 C_USB C_ADC C_VREG_IN C_VREG_OUT Y_MCU R_XOUT C_XIN C_XOUT', 'FLASH': 'U_FLASH C_FLASH R_FLASH_CS', 'VREF': 'R_REF_H R_REF_L C_REF',
         'DRIVER': 'U_DRV C_CP C_VCP C_VREG C_DRV_LOGIC R_ENABLE R_SLEEP', 'SHUNTS': 'R_SA R_SB R_IA R_IB C_IADC_A C_IADC_B', 'JST': 'J_MOTOR', 'LED': 'D_STATUS R_STATUS_R R_STATUS_G R_STATUS_B Q_STATUS_R Q_STATUS_G Q_STATUS_B R_STATUS_PD_R R_STATUS_PD_G R_STATUS_PD_B',
         'PWRLED': 'D_PWR R_PWR_LED', 'BUZZER': 'BZ1 Q_BUZZER D_BUZZER R_BUZZER_GATE R_BUZZER_PD C_BUZZER', 'NTC': 'TH_NTC R_NTC', 'ENCODER': 'U_ENCODER C_ENCODER C_ENCODER_BULK'}
listed = [p for v in PARTS.values() for p in v.split()]; assert len(listed) == len(set(listed)) and set(listed) == set(PC), ('parts in no block, or unknown', set(PC) ^ set(listed))
sysd = [json.loads(json.dumps(e)) for e in enc if e['type'].startswith('system_block')]
for e in sysd:
    if e['type'] == 'system_block_component' and e['name'] in PARTS: e['pcb_component_ids'] = [PC[p] for p in PARTS[e['name']].split()]
assert set(PARTS) <= {e.get('name') for e in sysd}

S = Sheets(1, -PC_Z, 6); case_sheets(S, ids, bsrc, bpcb); sid = {n: i for i, n in SC.items()}
board = S.stage('board', 'Board with its parts', bsrc, bpcb); mid = (0, (MOUTH - B) / 2, 0)
S.page('board', 'Board drawing')
S.view('board_top', 'Parts side', 'top', board, -90, 15, 200, 220, 4.4, mid)
S.dim(dict(x=-B, y=-B), dict(x=B, y=-B), '31.4', -20, 'x'); S.dim(dict(x=-13, y=-B), dict(x=13, y=-B), '26.0', -10, 'x'); S.dim(dict(x=-B, y=-B), dict(x=-B, y=B), '31.4', -20, 'y'); S.dim(dict(x=-B, y=-13), dict(x=-B, y=13), '26.0', -10, 'y')
S.dim(dict(x=XD, y=MOUTH), dict(x=XP, y=MOUTH), '12.85', 9, 'x'); S.dim(dict(x=B, y=B), dict(x=XP + 4.47, y=MOUTH), '0.49', 10, 'y')
S.notes(40, 112, ['BOARD (mm)', '31.4 x 31.4 x 1.6, 4 layers, square corners.', 'Two 4.4 holes on one diagonal, 26.0 apart in X and Y.', 'USB-C mouths 0.49 past the top edge, 12.85 apart.', 'All parts on this side. Encoder on the back is optional, not fitted.'])
S.page('wiring', 'Wiring')
S.view('wiring_top', 'Parts side', 'top', board, -90, -15, 190, 210, 4.4, mid)
S.notes(-196, 128, ['USB-C PORTS', 'DATA (left): computer. USB data, 5 V for the logic only.', 'POWER (right): USB-C PD charger. Starts at 9 V, firmware can ask for up to 20 V.'])
S.notes(45, 112, ['MOTOR CONNECTOR, JST-SH 4-PIN', 'Leads of a StepperOnline 14HM11-0404S:', 'B-  blue   (nearest the USB-Cs)', 'B+  red', 'A-  green', 'A+  black  (nearest the corner)', 'Never plug or unplug the motor while power is on.'])
S.notes(45, 52, ['PADS UNDER THE BOARD', 'Debug probe: 3V3, GND, SWDIO, SWCLK, RUN (reset).', 'BOOT + GND: short them while plugging in DATA. The', 'computer then shows the RP2040 as a USB drive for firmware.'])
S.notes(45, 13, ['FIRST POWER-UP', '1. DATA only: the red power LED lights. Check 3.3 V, load firmware.', '2. Plug the motor in with everything unpowered.', '3. PD charger on POWER. Keep SLEEP low until PD_GOOD is low', '   and the motor voltage reads right, then enable the driver.', '4. Current is fixed by the board: 0.35 A per phase.'])
m = S.m; z = PC_Z
S.label('DATA', (XD, 15.5, z + 1.5), sid['J_DATA'], m(x=XD)[0] - 16, m(y=MOUTH)[1] + 10); S.label('POWER', (XP, 15.5, z + 1.5), sid['J_PD'], m(x=XP)[0] + 10, m(y=MOUTH)[1] + 10)
for t, y in (('A+ black', -5.5), ('A- green', -4.5), ('B+ red', -3.5), ('B- blue', -2.5)): S.label(t, (13, y, z + 2.5), sid['J_MOTOR'], m(x=B)[0] + 8, m(y=y)[1] + (y + 4) * 5)
for t, n, at, x, y in (('Status LED', 'D_STATUS', (-8.4, 4.4, 1.2), m(x=-B)[0] - 32, m(y=4.4)[1]), ('Power LED', 'D_PWR', (-9.15, -0.8, 1.2), m(x=-B)[0] - 32, m(y=-0.8)[1]), ('Buzzer', 'BZ1', (-11, -5, 2), m(x=-B)[0] - 32, m(y=-5)[1]),
                       ('Driver', 'U_DRV', (-4.8, -11.1, 1.4), m(x=-4.8)[0] - 6, m(y=-B)[1] - 12), ('RP2040', 'U_MCU', (6, 3.6, 1.6), m(x=B)[0] + 8, m(y=6)[1])): S.label(t, (at[0], at[1], z + at[2]), sid[n], x, y)
json.dump(pure + extra + sysd + S.out, open(out_path, 'w')); print('main build:', S.n + 1, 'sheets,', len(NAMES), 'case parts,', len(sysd), 'system elements')
