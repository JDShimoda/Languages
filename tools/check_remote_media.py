"""Verify every changed media row at its public URL, size and digest."""
from pathlib import Path
import json,sys,subprocess,hashlib,urllib.request,concurrent.futures
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
base=sys.argv[2] if len(sys.argv)>2 else None
jobs=[]
for p in (root/'tools/media-maps').glob('*.json'):
 m=json.loads(p.read_text())
 if base:
  try:old=json.loads(subprocess.check_output(['git','-C',str(root),'show',base+':'+str(p.relative_to(root))],stderr=subprocess.DEVNULL))
  except subprocess.CalledProcessError:old={}
 else:old={}
 jobs.extend(v for k,v in m.items() if old.get(k)!=v)
def check(v):
 with urllib.request.urlopen('https://jdshimoda.github.io'+v['url'],timeout=60) as f:d=f.read()
 assert len(d)==v['bytes'] and hashlib.sha256(d).hexdigest()==v['sha256'],v['url']
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:list(ex.map(check,jobs))
print(len(jobs),'deployed changed media checked')
