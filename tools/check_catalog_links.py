from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote,urljoin
import json,re,collections,sys
ROOT=Path(sys.argv[1]).resolve()
media_map=json.loads((ROOT/'asset-map.json').read_text())
class H(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.links=[];self.scripts=[];self.in_script=False
 def handle_starttag(self,tag,attrs):
  if tag=='script':self.in_script=True
  self.links.extend((tag,k,v) for k,v in attrs if k in ('href','src','poster') and v)
 def handle_endtag(self,tag):
  if tag=='script':self.in_script=False
 def handle_data(self,d):
  if self.in_script:self.scripts.append(d)
media_urls={v['url'] for v in media_map.values()}
def check(page):
 p=H();text=page.read_text(errors='replace');p.feed(text);base='https://jdshimoda.github.io/Languages/'+page.relative_to(ROOT).as_posix()
 refs=[v for _,k,v in p.links]
 refs += [m.group(2) for script in p.scripts for m in re.finditer(r'([\"\'])([^\s\\\"\'<>]+\.(?:mp3|pdf|png|jpg|webp|svg)(?:\?[^\s\\\"\']*)?)\1',script,re.I)]
 bad=[];seen=set()
 for ref in refs:
  if ref in seen or ref.startswith(('data:','#','javascript:')):continue
  seen.add(ref);u=urlsplit(urljoin(base,ref))
  if u.netloc!='jdshimoda.github.io':continue
  if u.path in media_urls:continue
  if u.path.startswith('/Languages-Media-'):
   bad.append((ref,'external not mapped'));continue
  if not u.path.startswith('/Languages/'):continue
  rel=unquote(u.path[len('/Languages/'):]);t=ROOT/rel
  if not t.exists():bad.append((ref,'missing'))
 return bad
total=0
for cf in sorted(ROOT.glob('*/*/course.json')):
 c=cf.parent;pages=list(c.rglob('*.html'));bad=[]
 for p in pages:
  bad+= [(p.relative_to(c).as_posix(),)+b for b in check(p)]
 total+=len(bad)
 print(c.relative_to(ROOT),len(pages),'pages',len(bad),'bad',bad[:4])

if total:raise SystemExit(f"Catalogo non pubblicabile: {total} riferimenti mancanti")
