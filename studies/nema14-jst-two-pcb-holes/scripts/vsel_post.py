import json,sys; sys.path.insert(0,'/home/claude/rr')
from schmove import schmove
from rotcomp import rotcomp
d=json.load(open(sys.argv[1]))
for c,p in (('Q_BULK',(23.4,6.0)),('R_BULK_G',(20.4,7.3)),('D_BULK_CLAMP',(18.2,7.3)),('R_BULK_T',(20.4,5.0)),('D_BULK_Z',(20.4,2.95))):
  schmove(d,c,p)
d=[e for e in d if not (e['type']=='schematic_text' and e['schematic_text_id'].startswith('pro_text_inrush'))]
for i,t in enumerate(['USB-C inrush: C_BULK switched in only at 9-20 V,','off at 5 V before the PD contract.','Vgs = -(VBUS - 5.6 V) x 100k/122k, clamp 6.8 V']):
  d.append({'type':'schematic_text','schematic_text_id':f'pro_text_inrush_{i}','schematic_sheet_id':'schematic_sheet_3','text':t,'position':{'x':12.4,'y':6.6-0.42*i},'rotation':0,'font_size':0.21 if i else 0.23,'anchor':'left','color':'#17465b'})
d=[e for e in d if not (e['type']=='schematic_path' and e.get('schematic_path_id') in ('pro_nc_77','pro_nc_78','pro_nc_79','pro_nc_80'))]
d=[e for e in d if not (e['type']=='schematic_text' and e['schematic_text_id']=='pro_text_pd_i2c')]
T={'pro_text_9':'9/12/15/20 V request set by firmware over I2C; data and SBU contacts unused',
   'pro_text_12':'CH224A: 56 kΩ on CFG1 = 15 V at power-up; CFG2/CFG3 = I2C (0x22/0x23) on GPIO5/GPIO4.',
   'pro_text_13':'Firmware writes reg 0x0A: 0=5 V, 1=9 V, 2=12 V, 3=15 V, 4=20 V. D_TVS SMF22A allows 20 V.',
   'pro_text_41':'PD_VBUS = motor rail (9-20 V)    DATA_VBUS = programming USB 5 V'}
for e in d:
  if e['type']=='schematic_text' and e['schematic_text_id'] in T: e['text']=T[e['schematic_text_id']]
# PCB placement
def rot(name):
  s=next(e for e in d if e['type']=='source_component' and e['name']==name)
  return next(e for e in d if e['type']=='pcb_component' and e['source_component_id']==s['source_component_id'])['rotation']
rotcomp(d,'R_BULK_T',(0-rot('R_BULK_T'))%360,(-14.3,-8.05))
rotcomp(d,'D_BULK_CLAMP',(rot('D_BULK_Z')-rot('D_BULK_CLAMP'))%360,(-13.62,-7.1))
json.dump(d,open(sys.argv[2],'w'))
