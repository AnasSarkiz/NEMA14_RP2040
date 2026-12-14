import sys; sys.path.insert(0,'/home/claude/scripts')
from conn import *
d=load(sys.argv[1]); its,kn=items(d)
new={i['id'] for i in its if str(i['id'] if i['kind']!='seg' else i['id'][0]).startswith('usb_sym')}
v=violations(its,clear=0.15,only=new)
print('violations',len(v))
seen=set()
for dd,a,b in sorted(v,key=lambda z:z[0]):
  k=(a['id'] if a['kind']!='seg' else a['id'][0], b['id'] if b['kind']!='seg' else b['id'][0])
  if k in seen: continue
  seen.add(k); print(' ',dd,a['kind'],kn.get(a['net']),k[0],'|',b['kind'],b['comp'],kn.get(b['net']),k[1])
summary(d)
