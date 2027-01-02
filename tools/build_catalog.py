#!/usr/bin/env python3
"""Languages V2: build a standalone static catalog, PWA and reader from source courses."""
from pathlib import Path
from html import escape, unescape
from html.parser import HTMLParser
from urllib.parse import quote, unquote, urlsplit
import argparse, json, re, shutil, tarfile, os, hashlib, subprocess, sys
import media_mapping as media
from repair_editorial import repair
VERSION='2.7'
LANGS={
 'russian':('Russo','RU','Русский','Pietroburgo','#314d58','#9e5d47','#e5b975'),
 'greek':('Greco','EL','Ελληνικά','Atene','#1d4b68','#4391a3','#e5c78b'),
 'arabic':('Arabo','AR','العربية','Il Cairo','#52322d','#a05a36','#f1c276'),
 'portuguese':('Portoghese','BR','Português do Brasil','São Paulo','#28534d','#b75d47','#f1c785'),
 'spanish':('Spagnolo','ES','Español','Granada','#663b37','#c06e42','#f2bf75'),
 'german':('Tedesco','DE','Deutsch','Berlino','#34464e','#76734a','#eed49c'),
 'french':('Francese','FR','Français','Parigi','#3c4259','#a76b75','#f1cfa0'),
 'chinese':('Cinese','ZH','中文','Cina','#6b342f','#b56c47','#f3cd89'),
 'english':('Inglese','EN','English','Londra','#374e65','#8a5660','#e9c6a0')}
SKIP={'tools','author','qc','sorgenti','archivio-originale','node_modules','__pycache__','assets','tests','_site'}
LEVELS=('A1','A2','B1','B2','C1','C2')
SAFE_ASSET_SUFFIXES={'.html','.htm','.css','.js','.mjs','.json','.pdf','.mp3','.wav','.ogg','.m4a','.opus','.aac','.flac','.mp4','.webm','.png','.jpg','.jpeg','.webp','.avif','.gif','.svg','.ico','.woff','.woff2','.ttf','.otf','.txt','.vtt','.srt','.webmanifest'}
SHAPES={
 'russian': '<path d="M188 202V105h44v97M239 202V76h46v126M293 202V112h45v90M181 106q30-45 60 0M230 78q34-50 64 0M286 113q31-47 60 0M210 59v24M262 29v23M315 65v24M159 202h203v14H159z" /> <path d="M195 202v-32q16-14 30 0v32M248 202v-43q13-20 27 0v43M302 202v-27q13-14 27 0v27" fill="#172f35" opacity=".8"/>',
 'greek': '<path d="M157 128l104-57 105 57zM172 133h180v12H172zM182 145h15v58h-15zM220 145h14v58h-14zM254 145h14v58h-14zM289 145h14v58h-14zM326 145h14v58h-14zM169 203h186v9H169zM157 212h210v9H157z"/><path d="M185 128h152l-75-41z" fill="#193b50" opacity=".55"/>',
 'arabic': '<path d="M144 217l63-92 59 92zM202 217l73-115 75 115zM337 217V105h10v112M330 106h24l-12-24zM308 217v-38h53v38zM317 180q18-36 35 0zM265 107l-21 25 31-93z" opacity=".9"/>',
 'portuguese': '<path d="M156 215v-86h70v86zM230 215V99h48v116zM282 215v-68h71v68zM156 129l35-39 35 39zM230 99l24-33 24 33zM282 147l35-30 36 30z"/><path d="M168 151h12v18h-12zM193 151h12v18h-12zM245 119h16v33h-16zM294 161h16v22h-16zM323 161h16v22h-16z" fill="#22464b"/><path d="M163 225h198M182 225l-25 34M277 225l33 34" stroke="#f1c785" stroke-width="4" fill="none"/>',
 'spanish': '<path d="M146 215v-82h52v82zM204 215V104h49v111zM259 215v-67h56v67zM321 215V111h31v104zM144 133h56l-28-30zM204 104h50l-25-38zM321 111h31l-15-33zM279 215v-30q9-36 20 0v30" /><path d="M220 159v-21q9-15 17 0v21M160 177v-17q11-20 24 0v17M331 145v-14h10v14" fill="#522e2a"/>',
 'german': '<path d="M147 205h232v13H147zM151 191h224v13H151zM160 117h206v18H160zM151 104h224v13H151zM170 135h18v56h-18zM210 135h18v56h-18zM252 135h18v56h-18zM294 135h18v56h-18zM336 135h18v56h-18zM248 104V87h30v17M250 85l13-16 13 16z"/>',
 'french': '<path d="M263 39l-2 60-13 34-32 78h29l18-45 20 45h29l-33-78-14-34z"/><path d="M236 153h54M225 182h76M254 98h17" stroke="#f3d09e" stroke-width="4" fill="none"/><path d="M144 216v-35h57v35zM318 216v-44h50v44zM150 181l23-18 25 18zM321 172l21-23 23 23z"/>',
 'chinese': '<path d="M146 213l34-61 30 14 29-48 38 21 24-58 68 23v12l-61-20-24 60-42-21-26 48-31-15-27 53zM177 151v-20l36-5v40M272 137v-29l36-4v-23M314 81V66h40v29M312 66l22-21 22 21zM175 131l20-16 20 11z"/>',
 'english': '<path d="M160 215v-78h24v78zM187 215V83h42v132zM185 84l23-38 23 38zM194 108h28v29h-28zM240 215v-49h118v49zM247 166q52-63 104 0zM295 166v-45h6v45z" /><circle cx="208" cy="122" r="10" fill="#334659"/><path d="M208 115v8l5 3" stroke="#f4d0a2" stroke-width="2" fill="none"/>'
}
class Document(HTMLParser):
 def __init__(self):super().__init__();self.in_title=False;self.parts=[];self.hrefs=[];self.audio=False;self.images=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='title':self.in_title=True
  if tag=='a' and a.get('href'):self.hrefs.append(a['href'])
  if tag=='img' and a.get('src'):self.images.append(a['src'])
  if tag=='audio':self.audio=True
 def handle_endtag(self,tag):
  if tag=='title':self.in_title=False
 def handle_data(self,data):
  if self.in_title:self.parts.append(data)
def read_html(p):
 text=p.read_text(encoding='utf-8-sig',errors='replace')
 d=Document();d.feed(text);return text,d
def textval(m,k,default=''):
 v=m.get(k);return v.strip() if isinstance(v,str) and v.strip() else default
def relurl(src,dst):return '/'.join(quote(x,safe='') if x not in ('..','.') else x for x in Path(os.path.relpath(dst,src.parent)).parts)
def langinfo(k):return LANGS.get(k,(k.replace('-',' ').title(),k[:3].upper(),k.title(),'','#344f55','#8e6d50','#e7c892'))
def safe_file(root,p):
 try:return p.is_file() and p.resolve().is_relative_to(root.resolve()) and not p.is_symlink()
 except OSError:return False
def parse_metadata(p):
 try:
  m=json.loads((p/'course.json').read_text(encoding='utf-8-sig'));return m if isinstance(m,dict) else {}
 except (ValueError,OSError) as exc:
  if (p/'course.json').exists():print(f'WARNING {p}: {exc}')
  return {}
def course_cover(c,doc):
 candidates=[c/'cover.svg',c/'cover.png',c/'cover.jpg',c/'cover.webp',c/'modulo-01'/'cover.svg',c/'modulo-01'/'cover.png']
 for x in doc.images:
  u=urlsplit(x)
  if not u.scheme and not u.netloc:candidates.append(c/unquote(u.path))
 return next((p for p in candidates if (safe_file(c,p) or media.is_mapped(p)) and p.suffix.lower() in {'.svg','.png','.jpg','.jpeg','.webp','.avif'}),None)
def module_dirs(c):
 return [p for p in sorted(c.iterdir()) if p.is_dir() and not p.is_symlink() and re.fullmatch(r'(?:modulo|module|m)[-_ ]?\d+',p.name,re.I) and ((p/'index.html').is_file() or any(p.glob('*.pdf')))]
def loose_pdfs(c):
 # Only for unstructured courses; a cumulative volume alongside numbered folders is not another module.
 if module_dirs(c):return []
 return sorted(list(c.glob('*.pdf'))+list((c/'pdf').glob('*.pdf')) if (c/'pdf').is_dir() else list(c.glob('*.pdf')))
def discover(root):
 grouped={k:[] for k in LANGS}
 for lang in sorted(root.iterdir()):
  if not lang.is_dir() or lang.is_symlink() or lang.name.startswith('.') or lang.name in SKIP:continue
  for c in sorted(lang.iterdir()):
   if not c.is_dir() or c.is_symlink() or c.name.startswith('.'):continue
   dirs=module_dirs(c); loose=loose_pdfs(c); has_index=(c/'index.html').is_file()
   if not (has_index or dirs or loose):continue
   m=parse_metadata(c)
   if m.get('hidden') is True:continue
   if has_index:_,d=read_html(c/'index.html')
   else:d=Document()
   name=textval(m,'title',' '.join(''.join(d.parts).split()) or c.name.replace('-',' ').title())
   match=re.search(r'(?<![A-Z])([ABC][12])(?![A-Z])',c.name.upper()+' '+name.upper())
   level=textval(m,'level',match.group(1) if match else '')
   typ=textval(m,'type',textval(m,'category','')).lower()
   if not typ and re.search(r'\b(focus|eserciz|laboratorio|vocabolario|grammatica)',name,re.I):typ='focus'
   modules=len(dirs) or len(loose)
   if not modules and type(m.get('modules')) is int and m['modules']>0:modules=m['modules']
   grouped.setdefault(lang.name,[]).append(dict(title=name,level=level,modules=modules,type=typ,description=textval(m,'description'),path=c,cover=course_cover(c,d)))
 return grouped
def copy_course(src,dst):
 for p in sorted(src.rglob('*')):
  if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(src.resolve()):continue
  r=p.relative_to(src)
  if any(k.startswith('.') or k in {'sorgenti','author','qc','archivio-originale','__pycache__','node_modules'} for k in r.parts):continue
  if p.suffix.lower() not in SAFE_ASSET_SUFFIXES or media.is_mapped(p):continue
  target=dst/r;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
def install_assets(out):
 bundle=Path(__file__).with_name('hub-ui.tar.gz')
 if not bundle.is_file():raise RuntimeError('Manca tools/hub-ui.tar.gz: carica i due file insieme.')
 digest=hashlib.sha256(bundle.read_bytes()).hexdigest()
 if digest!=BUNDLE_SHA:raise RuntimeError('Versione grafica non corrispondente; carica i due file dello stesso pacchetto.')
 hub=out/'_hub';hub.mkdir()
 with tarfile.open(bundle,'r:gz') as tf:
  for m in tf:
   name=Path(m.name)
   if not m.isfile() or name.is_absolute() or '..' in name.parts:continue
   target=hub/name
   target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(tf.extractfile(m).read())
 shutil.copy2(hub/'sw.js',out/'sw.js');shutil.copy2(hub/'offline.html',out/'offline.html')
 manifest={'name':'Languages · Biblioteca','short_name':'Languages','description':'La tua biblioteca di corsi di lingua','start_url':'./','scope':'./','display':'standalone','background_color':'#f6f1e7','theme_color':'#203940','lang':'it','icons':[{'src':f'_hub/icon-{s}.png','sizes':f'{s}x{s}','type':'image/png','purpose':'any maskable'} for s in (192,512)]}
 (out/'manifest.webmanifest').write_text(json.dumps(manifest,ensure_ascii=False))
 (out/'.nojekyll').touch()
def save_cover(out,k):
 name,code,native,place,ink,mid,gold=langinfo(k)
 shape=SHAPES.get(k,'<path d="M158 174Q210 139 262 179Q314 139 366 174V220Q314 193 262 234Q210 193 158 220Z"/>')
 svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="270" viewBox="0 0 420 270"><defs><linearGradient id="sky" x2="1" y2="1"><stop stop-color="{ink}"/><stop offset="1" stop-color="{mid}"/></linearGradient><radialGradient id="glow"><stop stop-color="{gold}" stop-opacity=".7"/><stop offset="1" stop-color="{gold}" stop-opacity="0"/></radialGradient></defs><rect width="420" height="270" fill="url(#sky)"/><circle cx="291" cy="114" r="116" fill="url(#glow)"/><circle cx="291" cy="113" r="56" fill="{gold}" opacity=".72"/><path d="M0 193Q104 163 156 185T420 169V270H0Z" fill="{ink}" opacity=".50"/><g fill="{gold}" opacity=".88" transform="translate(24 9)">{shape}</g><path fill="{ink}" opacity=".78" d="M0 225Q90 204 179 226T420 225V270H0Z"/><g stroke="{gold}" stroke-opacity=".35" fill="none"><path d="M0 236Q85 216 163 236T420 235"/><path d="M0 244Q85 224 163 244T420 243"/><rect x="9" y="9" width="402" height="252" rx="4"/></g><rect width="150" height="270" fill="{ink}" opacity=".28"/></svg>'''
 p=out/'_hub'/'covers'/f'{k}.svg';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(svg);return p
PWA_SCRIPT="""<script>if('serviceWorker'in navigator&&location.protocol!=='file:')navigator.serviceWorker.register(SW,{updateViaCache:'none'}).catch(()=>{});let pendingInstall;const b=document.getElementById('install-app');window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();pendingInstall=e;if(b)b.hidden=false});if(b)b.addEventListener('click',async()=>{if(pendingInstall){pendingInstall.prompt();await pendingInstall.userChoice;pendingInstall=null;b.hidden=true}});window.addEventListener('appinstalled',()=>{if(b)b.hidden=true});</script>"""
def head(page,out,title):
 u=lambda p:relurl(page,p)
 return f'<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#203940"><meta name="apple-mobile-web-app-capable" content="yes"><title>{escape(title)}</title><link rel="stylesheet" href="{u(out/"_hub/hub.css")}"><link rel="manifest" href="{u(out/"manifest.webmanifest")}"><link rel="icon" href="{u(out/"_hub/icon-192.png")}"><link rel="apple-touch-icon" href="{u(out/"_hub/icon-180.png")}"></head><body>'
def install(page,out):
 return PWA_SCRIPT.replace('SW',json.dumps(relurl(page,out/'sw.js')+'?v=2.7-media2'))
def render_home(out,groups,covers):
 page=out/'index.html';n=sum(map(len,groups.values()))
 cards=[]
 for k,cs in groups.items():
  name,code,native,place,*_=langinfo(k);href=relurl(page,out/k/'index.html')
  cards.append(f'<a class="cover-card" href="{href}" data-q="{escape((name+" "+native+" "+place).lower(),quote=True)}"><img src="{relurl(page,covers[k])}" alt=""><div class="cover-content"><small>LANGUAGES / {escape(code)}</small><div><div class="cover-title">{escape(name)}</div><div class="cover-native">{escape(native)}</div></div><div class="cover-count">{len(cs)} {"corso" if len(cs)==1 else "corsi"} →</div></div></a>')
 return head(page,out,'Languages · Biblioteca')+f'<main class="hub-main"><div class="hub-brand"><img src="_hub/icon-192.png" alt=""> BIBLIOTECA PERSONALE</div><header class="hub-head"><h1>Languages.</h1><p>{len(groups)} lingue · {n} {"corso disponibile" if n==1 else "corsi disponibili"}</p></header><div class="hub-controls"><label>Trova una lingua<input id="search" type="search" placeholder="Cerca russo, greco..."></label><button id="install-app" type="button" hidden>Installa Languages</button></div><div class="hub-grid">{"".join(cards)}</div><p id="none" class="hub-empty" hidden>Nessuna lingua trovata.</p><footer class="hub-foot">Apri una copertina per esplorare i corsi, suddivisi per livello. Catalogo aggiornato automaticamente.</footer></main>'+install(page,out)+'''<script>const q=document.querySelector('#search');q.oninput=()=>{let any=false;for(const c of document.querySelectorAll('.cover-card')){c.hidden=!c.dataset.q.includes(q.value.trim().toLowerCase());if(!c.hidden)any=true;}document.querySelector('#none').hidden=any};</script></body></html>'''
def group_for(c):
 if c['type'] in {'focus','esercizi','laboratorio','practice','approfondimento','grammatica','vocaboli','lessico'}:return 'Focus ed esercizi'
 if c['level']:return c['level']
 return 'Altri percorsi'
def render_language(out,k,cs,cover):
 page=out/k/'index.html';name,code,native,place,*_=langinfo(k)
 sections={}
 for c in cs:sections.setdefault(group_for(c),[]).append(c)
 def sortkey(x):
  first=next((i for i,l in enumerate(LEVELS) if l==x or x.startswith(l)),6)
  return (first,x)
 chunks=[]
 for level,items in sorted(sections.items(),key=lambda x:sortkey(x[0])):
  cards=[]
  for c in items:
   target=out/c['path'].relative_to(ROOT)
   # Covers resolved to runtime copy, with generic language cover fallback.
   cv=out/c['cover'].resolve().relative_to(ROOT) if c['cover'] and c['cover'].resolve().is_relative_to(ROOT) else cover
   if not cv.is_file() and not media.is_mapped(cv):cv=cover
   meta=' · '.join(x for x in (c['level'],f"{c['modules']} moduli" if c['modules'] else '', 'Focus' if level=='Focus ed esercizi' else '') if x)
   cards.append(f'<a class="course-card" href="{relurl(page,target/"index.html")}" data-q="{escape((c["title"]+" "+c["description"]+" "+meta).lower(),quote=True)}"><img src="{media.url(cv) or relurl(page,cv)}" alt="" loading="lazy"><div class="course-body"><span class="course-kicker">{escape(meta or "Percorso")}</span><span class="course-title">{escape(c["title"])}</span><p class="course-desc">{escape(c["description"])}</p><span class="course-go">Apri il corso →</span></div></a>')
  chunks.append(f'<section class="level-section" data-level="{escape(level,quote=True)}"><h2>{escape(level)}</h2><div class="course-grid">{"".join(cards)}</div></section>')
 empty='<p class="hub-empty">Nessun corso per questa lingua. Quando ne aggiungerai uno, comparirà qui automaticamente.</p>' if not cs else ''
 opt=''.join(f'<option>{escape(x)}</option>' for x in sorted(sections,key=sortkey))
 return head(page,out,f'{name} · Languages')+f'<main class="hub-main"><a class="hub-breadcrumb" href="../index.html">← Tutta la biblioteca</a><header class="lang-hero"><img src="{relurl(page,cover)}" alt="{escape(place)}"><div><div class="hub-brand">{escape(native)} · {escape(code)}</div><h1>{escape(name)}</h1><p>{len(cs)} {"corso disponibile" if len(cs)==1 else "corsi disponibili"}</p></div></header><div class="hub-controls"><label>Cerca<input type="search" id="search" placeholder="Titolo, livello, argomento"></label><label>Livello o focus<select id="level"><option value="">Tutti</option>{opt}</select></label></div>{"".join(chunks)}{empty}<p id="none" class="hub-empty" hidden>Nessun risultato.</p></main>'+install(page,out)+'''<script>const q=document.querySelector('#search'),l=document.querySelector('#level');function filter(){let any=false;for(const s of document.querySelectorAll('.level-section')){for(const a of s.querySelectorAll('.course-card'))a.hidden=!a.dataset.q.includes(q.value.trim().toLowerCase());s.hidden=(l.value&&l.value!==s.dataset.level)||!s.querySelector('.course-card:not([hidden])');if(!s.hidden)any=true}document.querySelector('#none').hidden=any||!document.querySelector('.level-section')}q.oninput=filter;l.onchange=filter;</script></body></html>'''
def title_from_filename(p):
 return re.sub(r'[_-]+',' ',p.stem).strip()
def module_meta(d):
 try:
  m=json.loads((d/'module.json').read_text(encoding='utf-8-sig'))
  if isinstance(m,dict):return m
 except (OSError,ValueError):pass
 return parse_metadata(d)
def module_names(d):
 m=module_meta(d)
 return textval(m,'title_native',textval(m,'native_title')),textval(m,'title_it',textval(m,'title_italian',textval(m,'title')))
def visual_label(page,label):
 native,italian=module_names(page.parent)
 if native and italian:return f'<strong class="lh-native-title">{escape(native)}</strong><small class="lh-italian-title" style="display:block">{escape(italian)}</small>'
 return escape(label)
def module_label(d):
 m=module_meta(d);fallback=d.name.replace('-', ' ').replace('_',' ').title()
 pdf=next(iter(sorted(d.glob('*.pdf'))),None)
 return textval(m,'title',title_from_filename(pdf) if pdf else fallback)
def pdf_page(page,title,pdfs,audios):
 # Static fallback only when the author supplied no HTML player.
 docs=''.join(f'<p><a href="{relurl(page,p)}">{escape(p.name)}</a></p>' for p in pdfs)
 audio=''.join(f'<p>{escape(title_from_filename(p))}<br><audio controls preload="metadata" src="{relurl(page,p)}"></audio></p>' for p in audios)
 info='Ascolta e leggi.' if audios else 'PDF disponibile. Gli audio potranno essere aggiunti in seguito.'
 return f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title><style>body{{margin:0;background:#f6f1e7;color:#203940;font:16px/1.5 system-ui}}main{{max-width:760px;margin:auto;padding:20px}}h1{{font:32px Georgia,serif;text-transform:capitalize}}a{{color:#88444e}}audio{{width:100%;max-width:520px}}.reading{{white-space:pre-wrap;font:18px/1.65 Georgia,serif}}section{{margin-top:24px;border-top:1px solid #d5c9b9}}@media(prefers-color-scheme:dark){{body{{background:#172a2e;color:#f8e9d8}}a{{color:#efbd9a}}}}</style></head><body data-lh-pdf-only="{str(not audios).lower()}"><main><h1>{escape(title)}</h1><p>{info}</p>{docs}{audio}</main></body></html>"""
def module_entry(course, d):
 page=d/'index.html'; label=module_label(d)
 if page.exists():
  _,doc=read_html(page)
  # Use original title if explicit metadata exists, otherwise obtain module number and avoid generic repeated title.
  m=module_meta(d);label=textval(m,'title',d.name.replace('-',' ').replace('_',' ').title())
 else:
  pdfs=list(sorted(d.glob('*.pdf')))
  audios=sorted(p for p in d.rglob('*') if p.is_file() and p.suffix.lower() in {'.mp3','.m4a','.ogg','.wav','.opus','.aac'})
  if not pdfs:return None
  page.write_text(pdf_page(page,label,pdfs,audios),encoding='utf-8')
 return page,label
def ensure_modules(out,course,c):
 index=course/'index.html'
 entries=[]
 for d in module_dirs(course):
  v=module_entry(course,d)
  if v:entries.append(v)
 # For PDF supplied without folders, provide standalone module pages on generated index.
 if not entries:
  for i,p in enumerate(loose_pdfs(course),1):
   # If the existing player already handles its PDF collection, do not fabricate duplicate modules.
   if index.exists():break
   d=course/'_pdf-modules'/f'modulo-{i:02d}';d.mkdir(parents=True,exist_ok=True)
   page=d/'index.html';label=title_from_filename(p);page.write_text(pdf_page(page,label,[p],[]),encoding='utf-8');entries.append((page,label))
 if not index.exists():
  if not entries:return
  items=''.join(f'<a href="{relurl(index,p)}" style="display:block;padding:18px;border-bottom:1px solid #d5c9b9;color:inherit;text-decoration:none;text-transform:capitalize"> {visual_label(p,label)} →</a>' for p,label in entries)
  index.write_text(f'<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(c["title"])}</title><style>body{{background:#f6f1e7;color:#203940;font:16px system-ui;margin:0}}main{{max-width:800px;margin:auto;padding:24px}}h1{{font:38px Georgia,serif;text-transform:capitalize}}@media(prefers-color-scheme:dark){{body{{background:#182c30;color:#f8ebd9}}}}</style></head><body><main><h1>{escape(c["title"])}</h1><p>{len(entries)} moduli disponibili</p>{items}</main></body></html>',encoding='utf-8')
  return
 # New numbered modules may arrive later; keep curated existing navigation and append only missing entries.
 text,doc=read_html(index);existing=set()
 for h in doc.hrefs:
  u=urlsplit(h)
  if not u.scheme and not u.netloc: existing.add((index.parent/unquote(u.path)).resolve())
 missing=[(p,label) for p,label in entries if p.resolve() not in existing and p.parent.resolve() not in existing]
 if missing:
  items=''.join(f'<li><a href="{relurl(index,p)}">{visual_label(p,label)}</a></li>' for p,label in missing)
  section=f'<section style="max-width:900px;margin:12px auto;padding:16px 20px"><h2>Nuovi Moduli</h2><ul>{items}</ul></section>'
  index.write_text(re.sub(r'</body\s*>',lambda m:section+m.group(0),text,count=1,flags=re.I) if re.search(r'</body\s*>',text,re.I) else text+section,encoding='utf-8')
def pdf_candidates(page,course,doc,text,is_course):
 # Detect real local PDFs; root course menu receives only navigation unless it is a player itself.
 local=[]
 def add(p):
  if p.suffix.lower()=='.pdf' and (safe_file(course,p) or media.is_mapped(p)) and p.resolve() not in local:local.append(p.resolve())
 for href in doc.hrefs:
  u=urlsplit(href)
  if not u.scheme and not u.netloc:add(page.parent/unquote(u.path))
 for p in sorted(page.parent.glob('*.pdf')):add(p)
 for p in media.virtual_paths(page.parent,'.pdf'):
  if p.parent==page.parent:add(p)
 player=doc.audio or 'new Audio(' in text or 'new Audio (' in text or 'audio/' in text or 'audio.src' in text or 'id="play"' in text or "id='play'" in text
 if is_course and not player:return local
 if not player and not local:return []
 if not local and player:
  for p in sorted(course.rglob('*.pdf')):add(p)
  for p in media.virtual_paths(course,'.pdf'):add(p)
 return local
def native_titles(text,page,course,k):
 codes={'russian':'ru','greek':'el','arabic':'ar','portuguese':'pt','spanish':'es','german':'de','french':'fr','chinese':'zh','english':'en'}
 code=codes.get(k,''); native,italian=module_names(page.parent)
 # The established course template has <h2>Italian</h2> followed by <p lang=...>Native</p>.
 def swap(m):
  it,lang,nat=m.groups()
  if lang.lower().split('-')[0]!=code or not nat.strip() or not it.strip():return m.group(0)
  return f'<h2 lang="{lang}" class="lh-native-title">{nat}</h2><p class="lh-italian-title" lang="it">{it}</p>'
 if page==course/'index.html':
  return re.sub(r'<h2\b[^>]*>([^<]+)</h2>\s*<p\b[^>]*\blang=["\']([^"\']+)["\'][^>]*>([^<]+)</p>',swap,text,flags=re.I)
 # Explicitly native-first author markup is already correct; do not duplicate or replace it.
 pair=re.search(r'<h1\b([^>]*)>.*?</h1>\s*<p\b([^>]*)>',text,flags=re.S|re.I)
 if pair:
  def classes(attrs):
   match=re.search(r'\bclass\s*=\s*["\']([^"\']*)["\']',attrs,flags=re.I)
   return set(match.group(1).split()) if match else set()
  if 'lh-native-title' in classes(pair.group(1)) and 'lh-italian-title' in classes(pair.group(2)):return text
 # Module header with native/Italian pair, explicit metadata preferred. For unrelated templates leave markup intact.
 pat=r'(<div class="mast">.*?)(<h1[^>]*>)([^<]+)(</h1>)\s*<p class="sub">([^<]+)</p>'
 def mast(m):
  pref,h,t,end,sub=m.groups();parts=sub.split(' · ',1)
  if native and italian:nat,it=escape(native),escape(italian)
  elif len(parts)==2:nat,it=parts
  else:return m.group(0)
  return f'{pref}<h1 class="lh-native-title" lang="{code}">{nat}</h1><p class="sub lh-italian-title" lang="it">{it}</p><p class="lh-course-label">{t}</p>'
 result=re.sub(pat,mast,text,count=1,flags=re.S|re.I)
 if result==text and native and italian:
  result=re.sub(r'<h1\b[^>]*>[^<]+</h1>',lambda m:f'<h1 class="lh-native-title" lang="{code}">{escape(native)}</h1><p class="lh-italian-title" lang="it">{escape(italian)}</p>',text,count=1,flags=re.I)
 return result

def protect_audio_attacks(text):
 # Patch only the established synchronized course player, leaving unrelated author HTML untouched.
 # Male Piper voice can begin a few milliseconds BEFORE the cue in encoded MP3. Safari may
 # also lose part of the onset after a repeated pause/seek. Use contiguous playback for adjacent
 # phrases and a short pre-roll bounded to the silence between them for explicit jumps/loops.
 old_begin="function beginLine(){clearWait();let k=queue[pos];mark(k);let x=items()[k];A.currentTime=x.cue[0];status('Giro '+round+' · frase '+(k+1)+(twice?' · ascolto '+(reps+1):''));go()}"
 new_begin="""/* Languages 2.4: protect first syllables during exact jumps. */
function beginLine(){clearWait();let k=queue[pos];mark(k);let x=items()[k],prev=items()[k-1];const start=Math.max(0,prev?prev.cue[1]+.025:0,x.cue[0]-.30);if(Math.abs(A.currentTime-start)>.015||A.seeking)A.currentTime=start;status('Giro '+round+' · frase '+(k+1)+(twice?' · ascolto '+(reps+1):''));go()}
function advanceContinuous(){pos++;reps=0;let k=queue[pos];mark(k);status('Giro '+round+' · frase '+(k+1))}"""
 old_tick="if(playing&&!pending){if((mode==='queue'||mode==='single')&&queue.length){const x=items()[queue[pos]];const next=items()[queue[pos]+1];const end=next?Math.min(next.cue[0]-.08,x.cue[1]+.25):x.cue[1]+.15;if(A.currentTime>=end)endLine()}else if(mode==='free')sync(A.currentTime)}"
 new_tick="""if(playing&&!pending&&!A.seeking){if((mode==='queue'||mode==='single')&&queue.length){const k=queue[pos],x=items()[k],next=items()[k+1];const contiguous=mode==='queue'&&!shadow&&!twice&&pos+1<queue.length&&queue[pos+1]===k+1&&next;if(contiguous){while(pos+1<queue.length&&queue[pos+1]===queue[pos]+1&&A.currentTime>=items()[queue[pos+1]].cue[0])advanceContinuous()}else{const end=next?Math.min(next.cue[0]-.08,x.cue[1]+.25):x.cue[1]+.15;if(A.currentTime>=end)endLine()}}else if(mode==='free')sync(A.currentTime)}"""
 if old_begin in text and old_tick in text:
  return text.replace(old_begin,new_begin,1).replace(old_tick,new_tick,1)
 return text

def add_navigation(out,course,k):
 index=course/'index.html'
 for page in sorted(course.rglob('*.html'))+sorted(course.rglob('*.htm')):
  text,doc=read_html(page)
  already_patched='data-languages-shell=' in text
  if already_patched:
   # Upgrade the generated shell only; preserve author player, title, notes keys, scripts, content.
   text=re.sub(r'<script\b[^>]*\bdata-languages-shell=["\'][^"\']+["\'][^>]*>.*?</script\s*>','',text,flags=re.I|re.S)
   text=re.sub(r'<style\b[^>]*\bdata-languages-css=["\'][^"\']+["\'][^>]*>.*?</style\s*>','',text,flags=re.I|re.S)
   text=text.replace('<meta name="theme-color" content="#203940">','')
   doc=Document();doc.feed(text)
  text=protect_audio_attacks(text if already_patched else native_titles(text,page,course,k))
  pdfs=pdf_candidates(page,course,doc,text,page==index)
  opts=[{'href':media.url(p) or relurl(page,p),'label':p.stem.replace('_',' ')} for p in pdfs]
  missing_pdf=[]
  for href in doc.hrefs:
   u=urlsplit(href)
   if u.scheme or u.netloc:continue
   p=(page.parent/unquote(u.path)).resolve()
   if p.suffix.lower()=='.pdf' and p.is_relative_to(course.resolve()) and not safe_file(course,p) and not media.is_mapped(p):missing_pdf.append(href)
  cfg={'home':relurl(page,out/'index.html'),'lang':relurl(page,out/k/'index.html'),'langLabel':langinfo(k)[0],'course':relurl(page,index),'isCourse':page==index,'pdfs':opts,'missingPDFs':list(dict.fromkeys(missing_pdf)),'reader':relurl(page,out/'_hub/reader.html')+'?v=2.7-media2','sw':relurl(page,out/'sw.js')+'?v=2.7-media2','pdfOnly':'data-lh-pdf-only="true"' in text}
  text=media.rewrite_page(text,page)
  # Inline the small responsive shell in generated module pages: one coherent HTML version.
  css=(out/'_hub'/'shell.css').read_text();js=(out/'_hub'/'shell.js').read_text()
  # Remove conflicting author favicons while retaining all unrelated head metadata.
  text=re.sub(r'<link\b[^>]*\brel=["\'](?:shortcut icon|icon|apple-touch-icon|manifest)["\'][^>]*>', '',text,flags=re.I)
  assets=f'<style data-languages-css="2.7">{css}</style><meta name="theme-color" content="#203940"><link rel="manifest" href="{relurl(page,out/"manifest.webmanifest")}?v=2.7"><link rel="icon" type="image/png" sizes="192x192" href="{relurl(page,out/"_hub/icon-192.png")}?v=2.7"><link rel="apple-touch-icon" href="{relurl(page,out/"_hub/icon-180.png")}?v=2.7">'
  script=f'<script data-languages-shell="2.7" data-config="{escape(json.dumps(cfg,ensure_ascii=False),quote=True)}">{js}</script>'
  if re.search(r'</head\s*>',text,re.I):text=re.sub(r'</head\s*>',lambda m:assets+m.group(0),text,count=1,flags=re.I)
  else:text=assets+text
  if re.search(r'</body\s*>',text,re.I):text=re.sub(r'</body\s*>',lambda m:script+m.group(0),text,count=1,flags=re.I)
  else:text+=script
  page.write_text(text,encoding='utf-8')
def build(root,out):
 global ROOT;ROOT=root
 if out.resolve()==root.resolve() or out.resolve() in root.resolve().parents:raise ValueError('Output must not overwrite repository')
 if out.exists():raise ValueError('Output already exists; choose an empty new output path')
 if (root/'tools/voice-policy-2027-01-02.json').is_file():subprocess.run([sys.executable,str(root/'tools/check_voice_cast.py'),str(root)],check=True)
 media.load(root,out);groups=discover(root);out.mkdir(parents=True)
 install_assets(out);media.write_inventory(out)
 covers={k:save_cover(out,k) for k in groups}
 for k,cs in groups.items():
  for c in cs:
   dest=out/c['path'].relative_to(root);copy_course(c['path'],dest);ensure_modules(out,dest,c);repair(root,dest,k);add_navigation(out,dest,k)
  d=out/k;d.mkdir(exist_ok=True);(d/'index.html').write_text(render_language(out,k,cs,covers[k]),encoding='utf-8')
 (out/'index.html').write_text(render_home(out,groups,covers),encoding='utf-8')
 print(f'Languages {VERSION}: {len(groups)} lingue, {sum(map(len,groups.values()))} corsi')
BUNDLE_SHA='c4edc9372217efb46416ba10401bd780336d572932fad5c6a67b010ac336c47d'
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',default='.');p.add_argument('--output',default='_site');args=p.parse_args();build(Path(args.source).resolve(),Path(args.output).resolve())
