"""Languages 2.7 multi-course media inventory.
Only explicitly mapped, canonical sibling paths on the same origin. No network
calls during build, and no offloading/removal of any unmapped course asset.
"""
from pathlib import Path
from urllib.parse import quote,unquote,urljoin,urlsplit
import hashlib,html,json,re
MAP={};ROOT=None;OUT=None;COURSES=set()
PREFIX='/Languages/'
REPOS={
 'russian':'Russian','greek':'Greek','arabic':'Arabic','portuguese':'Portuguese',
 'spanish':'Spanish','german':'German','french':'French','chinese':'Chinese','english':'English',
}
SLUG=r'[a-z0-9]+(?:-[a-z0-9]+)*'
SUFFIX={'.pdf','.mp3','.png','.jpg','.jpeg','.webp','.avif','.svg','.gif','.wav','.ogg','.m4a','.opus','.aac','.flac','.mp4','.webm'}
MAX_BYTES=100*1024*1024

def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 return h.hexdigest()
def enc(p):return '/'.join(quote(x,safe='') for x in p.parts)
def require(condition,reason):
 if not condition:raise ValueError(reason)
def expected_url(path):
 # Path is a canonical, encoded, site-root-relative logical asset name.
 require(isinstance(path,str) and path.startswith(PREFIX),('unsupported external path',path))
 parts=path[len(PREFIX):].split('/',2)
 require(len(parts)==3,('missing course or asset',path));lang,slug,asset=parts
 require(lang in REPOS and re.fullmatch(SLUG,slug),('unsupported external course',path))
 try:raw=unquote(asset,errors='strict')
 except UnicodeError as exc:raise ValueError(('invalid encoding',path)) from exc
 p=Path(raw)
 # No dot segments, empty components, encoded separators, hidden filenames, control chars or escaping.
 require(not p.is_absolute() and '\\' not in raw and not any(ord(c)<32 or ord(c)==127 for c in raw) and all(x not in ('','.','..') and not x.startswith('.') for x in raw.split('/')) and p.suffix.lower() in SUFFIX and enc(p)==asset,('invalid media path',path))
 return f'/Languages-Media-{REPOS[lang]}/v1/{slug}/{asset}',PREFIX+lang+'/'+slug+'/',p

def validate_row(path,v):
 expected,course,p=expected_url(path)
 # Voice R2 is immutable and restricted to canonical story MP3 paths; all other
 # asset types retain the original one-to-one repository mapping.
 allowed={expected}
 if p.name=='storia.mp3' and p.parent.name=='audio' and re.fullmatch(r'modulo-[0-9]{2}',p.parent.parent.name):
  prefix,tail=expected.split('/v1/',1);slug,asset=tail.split('/',1)
  allowed.add(prefix+'/v1/'+slug+'/voice-r2/'+asset)
 require(isinstance(v,dict) and set(v)=={'url','sha256','bytes'} and v['url'] in allowed and isinstance(v['sha256'],str) and re.fullmatch(r'[0-9a-f]{64}',v['sha256']) and type(v['bytes'])==int and 0<v['bytes']<MAX_BYTES,('invalid manifest row',path))
 return course,p

def json_unique(pairs):
 out={}
 for key,value in pairs:
  require(key not in out,('duplicate JSON key',key));out[key]=value
 return out

def load(root,out):
 global MAP,ROOT,OUT,COURSES
 ROOT=root.resolve();OUT=out.resolve();MAP={};COURSES=set()
 for f in sorted((ROOT/'tools/media-maps').glob('*.json')):
  require(f.is_file() and not f.is_symlink(),('unsafe media map',str(f)))
  m=json.loads(f.read_text(encoding='utf-8-sig'),object_pairs_hook=json_unique);require(isinstance(m,dict),('invalid media map',str(f)))
  for path,v in sorted(m.items()):
   course,p=validate_row(path,v)
   require(path not in MAP,('duplicate media map path',path))
   MAP[path]=v;COURSES.add(course)
   local=ROOT/unquote(path[len(PREFIX):]);require(local.resolve().is_relative_to(ROOT),('unsafe local file',path))
   if local.exists() or local.is_symlink():require(local.is_file() and not local.is_symlink() and local.stat().st_size==v['bytes'] and sha(local)==v['sha256'],('local media differs from mapped version, update map intentionally',path))

def logical(p):
 p=Path(p).resolve()
 for base in (OUT,ROOT):
  if base is not None and p.is_relative_to(base):return PREFIX+enc(p.relative_to(base))
 return ''
def is_mapped(p):return logical(p) in MAP

def url(p):
 row=MAP.get(logical(p));return row['url'] if row else None

def virtual_paths(base,suffix):
 base=Path(base).resolve();prefix=logical(base).rstrip('/')+'/'
 if not prefix.startswith(PREFIX):return []
 return [base/unquote(k[len(prefix):]) for k in MAP if k.startswith(prefix) and k.lower().endswith(suffix)]

def write_inventory(out):
 (out/'asset-map.json').write_text(json.dumps(MAP,ensure_ascii=False,indent=2,sort_keys=True),encoding='utf-8')

def resolve(value,page):
 if not value or value.startswith(('#','data:','javascript:')):return value
 u=urlsplit(urljoin('https://jdshimoda.github.io'+logical(page),value));row=MAP.get(u.path)
 if u.scheme!='https' or u.netloc!='jdshimoda.github.io' or not row:return value
 return row['url']+('?' +u.query if u.query else '')+('#'+u.fragment if u.fragment else '')

def rewrite_page(text,page):
 if not any(logical(page).startswith(c) for c in COURSES) or not MAP:return text
 def attr(m):
  tag,q,v=m.groups();old=html.unescape(v);new=resolve(old,page)
  return tag+'='+q+html.escape(new,quote=True)+q if new!=old else m.group(0)
 def js_str(m):
  q,v=m.groups();new=resolve(v,page);return q+new+q if new!=v else m.group(0)
 def css_url(m):
  q,v=m.groups();new=resolve(v,page);return 'url('+q+new+q+')' if new!=v else m.group(0)
 def js_body(m):
  s=m[2]
  # The older master player assembles A.src dynamically. Only its exact legacy
  # expression is upgraded, using filenames proved by the per-course map.
  pat=r"A\.src\s*=\s*(['\"])audio/\1\s*\+\s*tab\s*\+\s*(['\"])\.mp3\2"
  mapped={p.stem:url(p) for p in virtual_paths(page.parent/'audio','.mp3') if p.parent==page.parent/'audio'}
  if mapped:
   s=re.sub(pat,lambda _:"A.src=("+json.dumps(mapped,ensure_ascii=True,separators=(',',':'))+")[tab]||('audio/'+tab+'.mp3')",s)
  # Only media strings with a path matching the verified manifest are rewritten.
  extensions='|'.join(re.escape(x[1:]) for x in sorted(SUFFIX))
  return m[1]+re.sub(r'([\"\'])([^\s\\\"\'<>]+\.(?:'+extensions+r')(?:\?[^\s\\\"\']*)?(?:#[^\s\\\"\']*)?)\1',js_str,s,flags=re.I)+m[3]
 text=re.sub(r'\b(href|src|poster)=([\"\'])(.*?)\2',attr,text,flags=re.I|re.S)
 text=re.sub(r'(<script\b[^>]*>)(.*?)(</script>)',js_body,text,flags=re.I|re.S)
 # CSS URL handling limited to explicit url() with no whitespace or escaped chars.
 text=re.sub(r'url\(([\"\']?)([^\s\\\"\'<>\)]+)\1\)',css_url,text,flags=re.I)
 return text
