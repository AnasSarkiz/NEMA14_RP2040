import json,sys,math
# Clip silkscreen paths/circles/text off exposed copper (smt pads, plated holes, untented vias).
CLR=0.05  # extra clearance from pad edge
def pad_boxes(d):
  out=[]
  for e in d:
    t=e['type']
    if t=='pcb_smtpad' and e.get('layer','top')in('top','bottom') and 'x' in e:
      w=e.get('width',2*e.get('radius',0)); h=e.get('height',2*e.get('radius',0))
      r=e.get('ccw_rotation',0)%180
      if r==90: w,h=h,w
      out.append((e.get('layer','top'),e['x'],e['y'],w/2,h/2))
    elif t=='pcb_smtpad' and 'points' in e:
      xs=[p['x'] for p in e['points']]; ys=[p['y'] for p in e['points']]
      out.append((e.get('layer','top'),(min(xs)+max(xs))/2,(min(ys)+max(ys))/2,(max(xs)-min(xs))/2,(max(ys)-min(ys))/2))
    elif t=='pcb_plated_hole':
      w=e.get('outer_width',e.get('outer_diameter',0)); h=e.get('outer_height',e.get('outer_diameter',0))
      if e.get('ccw_rotation',0)%180==90: w,h=h,w
      for L in('top','bottom'): out.append((L,e['x'],e['y'],w/2,h/2))
    elif t=='pcb_via' and not e.get('is_tented',True):
      r=e['outer_diameter']/2
      for L in('top','bottom'): out.append((L,e['x'],e['y'],r,r))
  return out
def inside(boxes,L,x,y,m):
  for (bl,cx,cy,hw,hh) in boxes:
    if bl==L and abs(x-cx)<hw+m and abs(y-cy)<hh+m: return True
  return False
def clip(d):
  boxes=pad_boxes(d); out=[]; nclip=0; ndrop=0
  for e in d:
    if e['type']=='pcb_silkscreen_path':
      L=e.get('layer','top'); m=CLR+e.get('stroke_width',0.1)/2
      pts=[(p['x'],p['y']) for p in e['route']]
      runs=[[]]; hit=False
      for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        n=max(1,int(math.hypot(x1-x0,y1-y0)/0.01))
        for k in range(n+1):
          x=x0+(x1-x0)*k/n; y=y0+(y1-y0)*k/n
          if inside(boxes,L,x,y,m):
            hit=True
            if runs[-1]: runs.append([])
          else:
            if not runs[-1] or (runs[-1][-1]!=(x,y)): runs[-1].append((x,y))
      if not hit: out.append(e); continue
      nclip+=1
      j=0
      for r in runs:
        # simplify collinear points
        if len(r)<2 or math.hypot(r[-1][0]-r[0][0],r[-1][1]-r[0][1])<0.08 and len(r)<10: continue
        s=r
        # decimate: keep corners
        dec=[s[0]]
        for i in range(1,len(s)-1):
          ax,ay=s[i][0]-dec[-1][0],s[i][1]-dec[-1][1]; bx,by=s[i+1][0]-s[i][0],s[i+1][1]-s[i][1]
          if abs(ax*by-ay*bx)>1e-6: dec.append(s[i])
        dec.append(s[-1])
        ne=dict(e); ne['pcb_silkscreen_path_id']=f"{e['pcb_silkscreen_path_id']}_c{j}"; j+=1
        ne['route']=[{'x':x,'y':y} for x,y in dec]; out.append(ne)
    elif e['type']=='pcb_silkscreen_circle':
      L=e.get('layer','top'); r=e.get('radius',0.1)
      c=e['center']
      if inside(boxes,L,c['x'],c['y'],CLR+r): ndrop+=1; continue
      out.append(e)
    else: out.append(e)
  return out,nclip,ndrop
def count(d):
  boxes=pad_boxes(d); n=0; pads=set()
  for e in d:
    if e['type']=='pcb_silkscreen_path':
      L=e.get('layer','top'); m=e.get('stroke_width',0.1)/2
      pts=[(p['x'],p['y']) for p in e['route']]
      for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        k_=max(1,int(math.hypot(x1-x0,y1-y0)/0.01))
        for k in range(k_+1):
          x=x0+(x1-x0)*k/k_; y=y0+(y1-y0)*k/k_
          for b in boxes:
            if b[0]==L and abs(x-b[1])<b[3]+m and abs(y-b[2])<b[4]+m: pads.add(b[1:3])
  return len(pads)
if __name__=='__main__':
  d=json.load(open(sys.argv[1]))
  print('pads touched by silk before',count(d))
  o,nc,nd=clip(d)
  print('clipped paths',nc,'dropped circles',nd,'pads touched after',count(o))
  if len(sys.argv)>2: json.dump(o,open(sys.argv[2],'w'))
