"""Exact, field-level diagnostics. This does not normalize/suppress any pcb_trace difference."""
import json

def first_diff(a,b,path=''):
 if type(a)!=type(b):return {'field':path,'archived':a,'fresh':b}
 if isinstance(a,dict):
  for k in sorted(set(a)|set(b)):
   if k not in a or k not in b:return {'field':path+'/'+k,'archived':a.get(k,'<absent>'),'fresh':b.get(k,'<absent>')}
   d=first_diff(a[k],b[k],path+'/'+k)
   if d:return d
 elif isinstance(a,list):
  if len(a)!=len(b):return {'field':path+'/length','archived':len(a),'fresh':len(b)}
  for i,(x,y) in enumerate(zip(a,b)):
   d=first_diff(x,y,path+'/'+str(i))
   if d:return d
 elif a!=b:return {'field':path,'archived':a,'fresh':b}
 return None

def assert_records(archived,fresh,typ):
 difference=first_diff(archived,fresh,typ)
 assert difference is None,json.dumps(difference,sort_keys=True)
