import sys,json; sys.path.insert(0,'/home/claude/scripts')
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle,Polygon as MP
from geom import *
def draw(ax,d,title,moved=(),notes=()):
  src,pc,cid,sp,pp,net=maps(d)
  T=lambda x,y:(-x,-y)  # rotate 180: USB edge (+Y) to bottom
  ax.add_patch(Rectangle((-15.7,-15.7),31.4,31.4,fc='#0b3d2e',ec='k'))
  for e in d:
    t=e['type']
    if t=='pcb_trace':
      for a,b in zip(e['route'],e['route'][1:]):
        if a.get('route_type')=='wire' and b.get('route_type')=='wire' and a['layer']=='top':
          (x1,y1),(x2,y2)=T(a['x'],a['y']),T(b['x'],b['y'])
          new=str(e['pcb_trace_id']).startswith('usb_sym')
          ax.plot([x1,x2],[y1,y2],color='#ffd54a' if new else '#c98a3a',lw=a.get('width',.16)*6,solid_capstyle='round',zorder=2)
    elif t=='pcb_smtpad' and e.get('layer')=='top':
      s=pad_shape(e); col='#e0e0e0'
      if s[0]=='poly': ax.add_patch(MP([T(*p) for p in s[1]],fc=col,zorder=3))
      elif s[0]=='circle': ax.add_patch(Circle(T(s[1],s[2]),s[3],fc=col,zorder=3))
      elif s[0]=='seg': ax.plot([T(s[1],s[2])[0],T(s[3],s[4])[0]],[T(s[1],s[2])[1],T(s[3],s[4])[1]],color=col,lw=s[5]*2*6,solid_capstyle='round',zorder=3)
      elif s[0]=='pill': ax.add_patch(Rectangle((T(s[1],s[2])[0]-s[3]/2,T(s[1],s[2])[1]-s[4]/2),s[3],s[4],fc=col,zorder=3))
    elif t=='pcb_via': ax.add_patch(Circle(T(e['x'],e['y']),e['outer_diameter']/2,fc='#bbb',ec='#555',lw=.3,zorder=4))
    elif t=='pcb_plated_hole': ax.add_patch(Circle(T(e['x'],e['y']),max(e['outer_width'],e['outer_height'])/2,fc='#ddd',zorder=4))
    elif t=='pcb_hole': ax.add_patch(Circle(T(e['x'],e['y']),e['hole_diameter']/2,fc='k',ec='w',zorder=5))
  for e in d:
    if e['type']=='pcb_courtyard_outline':
      n=pc[e['pcb_component_id']]
      if n in moved:
        pts=[T(p['x'],p['y']) for p in (e.get('outline') or e.get('points'))]
        ax.add_patch(MP(pts,fill=False,ec='#ff4fd8',lw=1.4,zorder=6))
  for (x,y,txt,c) in notes: ax.annotate(txt,T(x,y),color=c,fontsize=8,ha='center',zorder=9,bbox=dict(fc='k',alpha=.55,lw=0))
  for (hx,hy) in [(13,-13),(-13,13)]: ax.add_patch(Circle(T(hx,hy),2.9,fill=False,ec='cyan',ls='--',lw=1,zorder=7))
  ax.set_xlim(-16.5,16.5);ax.set_ylim(-17.5,16.5);ax.set_aspect('equal');ax.set_title(title);ax.axis('off')
b=load(sys.argv[1]); a=load(sys.argv[2])
fig,axs=plt.subplots(1,2,figsize=(16,8.6))
M=['J_DATA','C_IO10','R_REF_L','R_STATUS_PD_R','R_USB_SENSE_L','R_BUZZER_PD','R_PG']
draw(axs[0],b,'BEFORE (0.1.4): top, USB edge at bottom',moved=M,notes=[(10.35,17.0,'DATA x=+10.35','#7fd1ff'),(-4.75,17.0,'POWER x=-4.75','#ffb37f'),(2.8,15.9,'centres 15.10 mm | plug gap 4.60 mm','w')])
draw(axs[1],a,'AFTER (candidate): DATA -1.20 mm toward POWER',moved=M,notes=[(9.15,17.0,'DATA x=+9.15','#7fd1ff'),(-4.75,17.0,'POWER x=-4.75','#ffb37f'),(2.2,15.9,'centres 13.90 mm | plug gap 3.40 mm (10.5 mm plugs)','w'),(15.0,12.0,'R_PG / R_BUZZER_PD / R_USB_SENSE_L\nmoved to +X strip','#ff4fd8'),(3.37,11.4,'C_IO10, R_REF_L,\nR_STATUS_PD_R column','#ff4fd8')])
plt.tight_layout();plt.savefig(sys.argv[3],dpi=110)
