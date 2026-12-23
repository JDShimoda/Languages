#!/usr/bin/env python3
"""Build a no-dependencies static language library. Never modifies source courses."""
from pathlib import Path
from html import escape, unescape
from html.parser import HTMLParser
from urllib.parse import quote
import argparse, json, re, shutil

LANGS={'russian':('Russo','RU'),'greek':('Greco','EL'),'arabic':('Arabo','AR'),'portuguese':('Portoghese','PT'),'spanish':('Spagnolo','ES'),'german':('Tedesco','DE'),'french':('Francese','FR'),'chinese':('Cinese','ZH'),'english':('Inglese','EN')}
SKIP={'tools','author','qc','sorgenti','archivio-originale','node_modules','__pycache__','assets','tests','_site'}
class TitleParser(HTMLParser):
    def __init__(self): super().__init__();self.on=False;self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag=='title': self.on=True
    def handle_endtag(self,tag):
        if tag=='title': self.on=False
    def handle_data(self,data):
        if self.on:self.parts.append(data)
def title_of(p):
    t=TitleParser();t.feed(p.read_text(encoding='utf-8-sig',errors='replace')[:200000]);return ' '.join(''.join(t.parts).split())
def read_meta(p):
    f=p/'course.json'
    if not f.exists():return {}
    try:
        v=json.loads(f.read_text(encoding='utf-8-sig'))
        return v if isinstance(v,dict) else {}
    except (ValueError,OSError) as exc:
        print(f'WARNING {f}: {exc}');return {}
def string(m,key,default):
    v=m.get(key);return v.strip() if isinstance(v,str) and v.strip() else default
def safe_copy(src,dst):
    shutil.copytree(src,dst,dirs_exist_ok=True,ignore=lambda base,names:[n for n in names if n.startswith('.') or n in {'sorgenti','author','qc','archivio-originale','__pycache__','node_modules'} or n.endswith(('.py','.ps1','.bat','.exe','.zip','.pem','.key')) or (Path(base)/n).is_symlink()])
def discover(root):
    grouped={k:[] for k in LANGS}
    for lang in sorted(root.iterdir()):
        if not lang.is_dir() or lang.is_symlink() or lang.name.startswith('.') or lang.name in SKIP:continue
        for c in sorted(lang.iterdir()):
            if not c.is_dir() or c.is_symlink() or c.name.startswith('.') or not (c/'index.html').is_file():continue
            m=read_meta(c)
            if m.get('hidden') is True:continue
            name=string(m,'title',title_of(c/'index.html') or c.name.replace('-',' ').title())
            matched=re.search(r'(?<![A-Z])([ABC][12])(?:\b|[-–])',c.name.upper()+' '+name.upper())
            level=string(m,'level',matched.group(1) if matched else '')
            modules=len([p for p in c.iterdir() if p.is_dir() and re.fullmatch(r'modulo-\d+',p.name) and (p/'index.html').is_file()])
            if not modules and (c/'pdf').is_dir(): modules=len(list((c/'pdf').glob('*.pdf')))
            if isinstance(m.get('modules'),int) and m['modules']>0:modules=m['modules']
            grouped.setdefault(lang.name,[]).append(dict(title=name,level=level,modules=modules,description=string(m,'description',''),path=c,href=quote(lang.name,safe='')+'/'+quote(c.name,safe='')+'/index.html'))
    return grouped
STYLE="""
:root{color-scheme:light dark;--paper:#f4efe6;--ink:#263733;--muted:#665f56;--line:#d5c9b9;--panel:#fffaf1;--accent:#a1492e}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:1120px;padding:48px 24px 80px;margin:auto}header{border-bottom:1px solid var(--line);padding-bottom:26px;margin-bottom:26px}
.eyebrow{letter-spacing:.18em;text-transform:uppercase;font-size:12px;font-weight:700;color:var(--accent)}
h1{font:clamp(2.6rem,6vw,5rem)/1.05 Georgia,serif;letter-spacing:-.04em;margin:12px 0}
p{margin:.5em 0;color:var(--muted)}.controls{display:flex;gap:12px;flex-wrap:wrap;margin:0 0 32px}.controls label{flex:1;min-width:180px}
input,select{width:100%;font:inherit;min-height:44px;background:var(--panel);color:var(--ink);border:1px solid var(--line);padding:10px 12px;border-radius:8px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr));gap:18px}
section{border:1px solid var(--line);background:var(--panel);border-radius:16px;padding:20px;align-self:start;min-width:0}section[hidden],a[hidden]{display:none}
section header{display:flex;align-items:center;justify-content:space-between;margin:0 0 12px;padding:0 0 10px}.lang{font:24px/1.1 Georgia,serif;margin:0}.tag{font-weight:700;font-size:13px;letter-spacing:.08em;color:var(--accent)}
a.course{display:block;color:inherit;text-decoration:none;padding:14px 0;border-bottom:1px solid var(--line)}a.course:last-child{border:0}a.course:hover .title,a.course:focus-visible .title{color:var(--accent);text-decoration:underline}
.title{display:block;font-weight:650;font-size:18px}.details{font-size:13px;color:var(--accent);margin-top:5px}.desc{font-size:14px;color:var(--muted);margin:7px 0 0}.empty{font-size:14px;color:var(--muted)}footer{margin-top:30px;font-size:13px;color:var(--muted)}
@media(prefers-color-scheme:dark){:root{--paper:#1e2725;--ink:#f2e9db;--muted:#c0b9ac;--line:#4e5650;--panel:#2a3531;--accent:#efad84}}
"""
def render(groups):
    n=sum(map(len,groups.values()))
    chunks=[]
    for key,courses in groups.items():
        name,code=LANGS.get(key,(key.replace('-',' ').title(),key[:3].upper()))
        cards=[]
        for c in courses:
            text=' · '.join(x for x in [c['level'],f"{c['modules']} moduli" if c['modules'] else ''] if x)
            cards.append(f'<a class="course" href="{escape(c["href"],quote=True)}"><span class="title">{escape(c["title"])}</span><div class="details">{escape(text)}</div><p class="desc">{escape(c["description"])}</p><span class="details">Apri il corso →</span></a>')
        chunks.append(f'<section data-lang="{escape(key,quote=True)}"><header><h2 class="lang">{escape(name)}</h2><span class="tag">{escape(code)} · {len(courses)}</span></header>'+(''.join(cards) if cards else '<p class="empty">Nessun corso per ora.</p>')+'</section>')
    options=''.join(f'<option value="{escape(k,quote=True)}">{escape(LANGS.get(k,(k.title(),""))[0])}</option>' for k in groups)
    return '<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Languages · Biblioteca</title><style>'+STYLE+'</style><main><header><div class="eyebrow">Studio personale / Biblioteca</div><h1>Languages.</h1><p>'+str(n)+' corsi disponibili · Apri un corso, ascolta e studia dove vuoi.</p></header><div class="controls"><label>Cerca<input id="search" type="search" placeholder="Titolo o livello"></label><label>Lingua<select id="lang"><option value="">Tutte le lingue</option>'+options+'</select></label></div><div class="grid">'+''.join(chunks)+'</div><p id="none" hidden>Nessun risultato.</p><footer>Catalogo aggiornato automaticamente a ogni nuova pubblicazione.</footer></main><script>const q=document.querySelector("#search"),l=document.querySelector("#lang"),sections=[...document.querySelectorAll("section[data-lang]")];function filter(){let any=false;for(const s of sections){const cards=[...s.querySelectorAll("a.course")],query=q.value.trim().toLowerCase();for(const a of cards)a.hidden=!!query&&!a.textContent.toLowerCase().includes(query);s.hidden=(l.value&&l.value!==s.dataset.lang)||(query&&!cards.some(a=>!a.hidden));if(!s.hidden)any=true;}document.querySelector("#none").hidden=any;}q.addEventListener("input",filter);l.addEventListener("change",filter);</script></html>'
def build(root,out):
    groups=discover(root)
    if out.resolve()==root.resolve() or out.resolve() in root.resolve().parents:raise ValueError('Output must not overwrite repository')
    if out.exists():raise ValueError('Output already exists; choose an empty new output path')
    out.mkdir(parents=True)
    for cs in groups.values():
        for c in cs: safe_copy(c['path'],out/c['path'].relative_to(root))
    (out/'index.html').write_text(render(groups),encoding='utf-8')
    (out/'.nojekyll').touch()
    print(f'Built {sum(map(len,groups.values()))} courses')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',default='.');p.add_argument('--output',default='_site');args=p.parse_args()
    build(Path(args.source).resolve(),Path(args.output).resolve())
