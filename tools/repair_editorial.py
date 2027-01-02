"""Reconcile migrated course indexes with the approved Russian master.
Source courses, module HTML, audio, PDF, and study storage stay untouched.
"""
import re, subprocess
from pathlib import Path
KEYS={
 'spanish/la-carta-verde':('es','es_la-carta-verde_M', '#936e35','#d7bb79'),
 'arabic/il-ponte-delle-famiglie':('ar','arCourse_il-ponte-delle-famiglie_A2_M','#966235','#d2ae76'),
 'portuguese/o-brasil-de-bicicleta':('pt-BR','o-brasil-de-bicicleta_M','#2f7274','#8dc9c6')
}
def repair(root, dest, kind):
 rel=dest.parent.name+'/'+dest.name
 if rel=='german/die-buchhandlung-der-geheimnisse':
  for a,b in [(1,20),(21,50)]:
   files=[dest/f'modulo-{i:02d}'/f'Die_Buchhandlung_Der_Geheimnisse_M{i:02d}.pdf' for i in range(a,b+1)]
   output=dest/f'Die_Buchhandlung_Der_Geheimnisse_Moduli_{a:02d}-{b:02d}.pdf'
   if not output.exists():subprocess.run(['pdfunite',*map(str,files),str(output)],check=True)
 if rel not in KEYS:return
 lang,key,accent,dark=KEYS[rel]
 page=dest/'index.html'; s=page.read_text()
 master=(root/'russian/la-partitura-dell-inverno/index.html').read_text()
 css=re.search(r'<style[^>]*>(.*?)</style>',master,re.S)[1]
 old=re.search(r'<style[^>]*>(.*?)</style>',s,re.S)[1]
 fonts=''.join(re.findall(r'@font-face\s*\{[^}]+\}',old))
 css=css.replace('#88444e',accent).replace('#d6979c',dark)
 css+='a{color:var(--accent)}.link{display:inline-block;margin:5px 10px 5px 0;font-weight:650}.audio-label{font-size:12px;color:var(--accent)}.hero div{min-width:0}.hero h1{overflow-wrap:anywhere}.status[data-completed=true]{color:var(--ink)}'
 if lang=='ar':
  fonts+="@font-face{font-family:CourseNaskh;src:url('fonts/NotoNaskhArabic-Regular.ttf')}@font-face{font-family:CourseNaskh;src:url('fonts/NotoNaskhArabic-Bold.ttf');font-weight:700}"
  css+=".unit b[lang=ar]{font:700 19px/1.5 CourseNaskh,serif;text-align:right;direction:rtl}.hero h1[lang=ar]{font-family:CourseNaskh,serif;line-height:1.35}"
 s=re.sub(r'<style[^>]*>.*?</style>',lambda _: '<style>'+fonts+css+'</style>',s,count=1,flags=re.S)
 def card(m):
  original=m.group(); n=re.search(r'modulo-(\d+)/',original)[1]
  img=re.search(r'<img\b[^>]+>',original)[0]
  if ' alt=' not in img:img=img[:-1]+' alt="">'
  if ' loading=' not in img:img=img[:-1]+' loading="lazy">'
  title=re.search(r'<h2[^>]*>(.*?)</h2>',original,re.S)[1]
  italian=re.search(r'<p[^>]*>(.*?)</p>',original,re.S)[1]
  if lang=='es':extra=re.findall(r'<small[^>]*>(.*?)</small>',original,re.S)[-1]
  elif lang=='ar':extra=re.findall(r'<p[^>]*>(.*?)</p>',original,re.S)[-1]
  else:extra=re.findall(r'<span[^>]*>(.*?)</span>',original,re.S)[-1]
  label='MODULO '+n
  if lang=='pt-BR':
   place=re.search(r'<small[^>]*>(.*?)</small>',original,re.S)[1].split(' · ',1)
   if len(place)>1:label+=' · '+place[1]
  return '<a class="unit" href="modulo-'+n+'/index.html">'+img+'<span><small class="num">'+label+'</small><b lang="'+lang+'" class="lh-native-title">'+title+'</b><small class="lh-italian-title" lang="it">'+italian+'</small><small class="goal">'+extra+'</small><span class="status" id="s'+n+'">Da iniziare</span></span></a>'
 s,count=re.subn(r'<a class="unit"[^>]*>.*?</a>',card,s,flags=re.S)
 assert count==50,(rel,count)
 if lang=='es':
  s=s.replace('<main>','<main class="wrap">',1).replace('<span>LANGUAGES · SPAGNOLO A2</span>','<div class="k">LANGUAGES · SPAGNOLO A2</div>',1)
  s=s.replace('<p>La lettera verde</p>','<p class="sub" lang="it">La lettera verde</p>',1)
 elif lang=='ar':s=s.replace('<h2>Il ponte delle famiglie</h2>','<p class="sub" lang="it">Il ponte delle famiglie</p>',1)
 else:
  s=s.replace('<p>Il Brasile in bicicletta</p>','<p class="sub" lang="it">Il Brasile in bicicletta</p>',1)
  s=s.replace('<h3>Parte I','<p class="progress" id="repair-progress" aria-live="polite"></p><h2>Parte I',1).replace('Moduli 01–20</h3>','Moduli 01–20</h2>',1).replace('<h3>Parte II','<h2>Parte II',1).replace('Moduli 21–50</h3>','Moduli 21–50</h2>',1)
 js="""<script>(()=>{let done=0;for(let i=1;i<=50;i++){const n=String(i).padStart(2,'0'),e=document.getElementById('s'+n);try{const r=JSON.parse(localStorage.getItem('PREFIX'+n+'_v1')||'{}');if(r.completed){done++;e.dataset.completed='true';e.textContent='Completato'}else if(r.textCompleted||Object.keys(r.answers||{}).length){e.textContent='In corso'}}catch(_){}}const p=document.getElementById('repair-progress');if(p)p.textContent=done+' / 50 moduli completati';})();</script>""".replace('PREFIX',key)
 s=s.replace('</body>',js+'</body>')
 page.write_text(s)

# Complete the shared index pattern, including the legacy Spanish A1 display.
_repair_migrated = repair
def repair(root, dest, kind):
 _repair_migrated(root, dest, kind)
 rel=dest.parent.name+'/'+dest.name
 page=dest/'index.html'
 if rel=='spanish/el-bosque-que-escucha':
  s=page.read_text()
  css=re.search(r'<style[^>]*>(.*?)</style>',(root/'russian/la-partitura-dell-inverno/index.html').read_text(),re.S)[1]
  css=css.replace('#88444e','#527a56').replace('#d6979c','#a9ce9d')
  s=re.sub(r'<style[^>]*>.*?</style>',lambda _: '<style>'+css+'</style>',s,count=1,flags=re.S)
  def status(m):
   card=m.group(0); n=re.search(r'modulo-(\d+)/',card)[1]
   if n=='51':return card
   return card.replace('<small>MODULO','<small class="num">MODULO',1).replace('<b>','<b lang="es" class="lh-native-title">',1).replace('</span></a>','<span class="status" id="s'+n+'">Da iniziare</span></span></a>')
  s,count=re.subn(r'<a class="unit"[^>]*>.*?</a>',status,s,flags=re.S);assert count==51
  s=s.replace('</body>',"""<script>(()=>{for(let i=1;i<=50;i++){let n=String(i).padStart(2,'0'),e=document.getElementById('s'+n);try{const r=JSON.parse(localStorage.getItem('esBosque_M'+n+'_potenziato_v1')||'{}');if(r.completed){e.dataset.completed='true';e.textContent='Completato'}else if(r.textCompleted||Object.keys(r.answers||{}).length)e.textContent='In corso'}catch(_){}}})();</script></body>""")
  page.write_text(s)
 elif rel in KEYS:
  s=page.read_text()
  cover=re.search(r'<img\b[^>]*src="([^"]+)"',s)[1]
  card='<div class="grid"><a class="unit" href="modulo-51/index.html"><img loading="lazy" src="'+cover+'" alt=""><span><small class="num">MODULO 51 · ROMANZO</small><b>Il romanzo completo</b><small>Leggi e ascolta la storia integrale</small></span></a></div>'
  if rel.startswith('portuguese/'):
   s=s.replace('<h3>51 · Il romanzo completo</h3><a href="modulo-51/index.html">Leggi e ascolta il romanzo integrale</a>','<h2>51 · Il romanzo completo</h2>'+card,1)
  else:
   s=s.replace('</main>','<h2>51 · Il romanzo completo</h2>'+card+'</main>',1)
  page.write_text(s)
