import json,sys
sys.path.insert(0,'/home/claude/rr')
from PIL import Image,ImageDraw,ImageFont
import ba_review
def render(path,title):
  win=(-11.5,15.7,3.5,15.9); S=40
  im=ba_review.render(path,title,win,S=S,body=False)
  d=json.load(open(path)); dr=ImageDraw.Draw(im,'RGBA')
  X0,X1,Y0,Y1=win; T=lambda x,y:((x-X0)*S,(Y1-y)*S+50)
  sc={e['source_component_id']:e['name'] for e in d if e['type']=='source_component'}
  cs={}
  for e in d:
    if e['type']=='pcb_component' and sc[e['source_component_id']] in('J_PD','J_DATA'):
      c=e['center']; cs[sc[e['source_component_id']]]=c['x']
      dr.rectangle([T(c['x']-4.47,15.7),T(c['x']+4.47,8.0)],outline=(120,200,255,255),width=3)
      dr.line([T(c['x'],7.2),T(c['x'],15.8)],fill=(255,210,0,255),width=2)
    if e['type']=='pcb_component' and sc[e['source_component_id']] in('C_IO10','R_PG','D_BUZZER'):
      c=e['center']; dr.ellipse([T(c['x']-0.6,c['y']+0.6),T(c['x']+0.6,c['y']-0.6)],outline=(255,80,200,255),width=3)
  f=ImageFont.load_default(size=26)
  y=5.2; a,b=cs['J_DATA'],cs['J_PD']
  dr.line([T(a,y),T(b,y)],fill=(255,210,0,255),width=3)
  for x in (a,b): dr.line([T(x,y-0.3),T(x,y+0.3)],fill=(255,210,0,255),width=3)
  dr.text(T((a+b)/2,y+0.5),f"{b-a:.2f} mm centre to centre",fill=(255,230,120),font=f,anchor='mm')
  return im
A=render(sys.argv[1],'BEFORE (v0.1.19)'); B=render(sys.argv[2],'AFTER: 12.85 mm port spacing')
o=Image.new('RGB',(A.width,A.height*2+12),(0,0,0)); o.paste(A,(0,0)); o.paste(B,(0,A.height+12)); o.save(sys.argv[3]); print(o.size)
