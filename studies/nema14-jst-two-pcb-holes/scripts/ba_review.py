import json,sys,math
sys.path.insert(0,'/home/claude/rr')
from PIL import Image,ImageDraw,ImageFont
from silkclip import pad_boxes,inside,CLR
def render(path,title,win,S=60,body=True):
  X0,X1,Y0,Y1=win; d=json.load(open(path)); W=int((X1-X0)*S); H=int((Y1-Y0)*S)
  im=Image.new('RGB',(W,H+50),(18,52,38)); dr=ImageDraw.Draw(im,'RGBA')
  T=lambda x,y:((x-X0)*S,(Y1-y)*S+50)
  sc={e['source_component_id']:e['name'] for e in d if e['type']=='source_component'}
  pc={e['pcb_component_id']:sc[e['source_component_id']] for e in d if e['type']=='pcb_component'}
  for e in d:
    if e['type']=='pcb_trace':
      for a,b in zip(e['route'],e['route'][1:]):
        if a.get('layer')=='top' and b.get('layer')=='top' and 'x' in a and 'x' in b:
          dr.line([T(a['x'],a['y']),T(b['x'],b['y'])],fill=(190,130,60,255),width=max(1,int(a.get('width',.15)*S)))
  boxes=pad_boxes(d)
  for (L,cx,cy,hw,hh) in boxes:
    if L!='top': continue
    dr.rectangle([T(cx-hw,cy+hh),T(cx+hw,cy-hh)],fill=(225,190,90,255))
  for e in d:
    if e['type']=='pcb_via': dr.ellipse([T(e['x']-.225,e['y']+.225),T(e['x']+.225,e['y']-.225)],fill=(160,160,160))
  bad=0
  for e in d:
    if e['type']=='pcb_silkscreen_path' and e.get('layer','top')=='top':
      pts=[T(p['x'],p['y']) for p in e['route']]
      dr.line(pts,fill=(245,245,245,255),width=max(1,int(0.1*S)))
      for a,b in zip(e['route'],e['route'][1:]):
        n=max(1,int(math.hypot(b['x']-a['x'],b['y']-a['y'])/0.02))
        for k in range(n+1):
          x=a['x']+(b['x']-a['x'])*k/n; y=a['y']+(b['y']-a['y'])*k/n
          if inside(boxes,'top',x,y,0.05):
            bad+=1; X,Y=T(x,y); dr.ellipse([X-4,Y-4,X+4,Y+4],fill=(255,40,40,255))
    if e['type']=='pcb_silkscreen_circle' and e.get('layer','top')=='top':
      c=e['center']; r=e.get('radius',.1); dr.ellipse([T(c['x']-r,c['y']+r),T(c['x']+r,c['y']-r)],outline=(245,245,245),width=2)
  if body:
    for e in d:
      if e['type']=='pcb_component' and pc[e['pcb_component_id']]=='BZ1':
        c=e['center']; dr.rectangle([T(c['x']-2.5,c['y']+2.5),T(c['x']+2.5,c['y']-2.5)],outline=(80,170,255,255),width=3)
      if e['type']=='pcb_component' and pc[e['pcb_component_id']]=='D_BULK_CLAMP':
        c=e['center']; dr.rectangle([T(c['x']-0.3,c['y']+0.5),T(c['x']+0.3,c['y']-0.5)],outline=(255,60,200,255),width=3)
  f=ImageFont.load_default(size=26)
  dr.text((10,10),f"{title}   silk-on-pad points: {bad}",fill=(255,255,255),font=f)
  return im
def pair(a,b,ta,tb,win,out,**k):
  A=render(a,ta,win,**k); B=render(b,tb,win,**k)
  o=Image.new('RGB',(A.width+B.width+20,A.height),(0,0,0)); o.paste(A,(0,0)); o.paste(B,(A.width+20,0)); o.save(out)
if __name__=='__main__':
  pair(sys.argv[1],sys.argv[2],'BEFORE (v0.1.18)','AFTER',tuple(map(float,sys.argv[3].split(','))),sys.argv[4],S=int(sys.argv[5]) if len(sys.argv)>5 else 60)
