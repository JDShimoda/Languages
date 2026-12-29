/* Module 51. Uses chapter MP3s already provided by the corresponding modules. */
(()=>{'use strict';
const data=JSON.parse(document.getElementById('data').textContent),chs=data.chapters,
 $=id=>document.getElementById(id),audio=$('audio'),seek=$('seek'),chapter=$('chapter'),reader=$('reader'),
 total=chs.reduce((a,c)=>a+c.duration,0),key='arNovelMappaAcque51_v1';
let idx=0,pending=null,wantPlay=false,lastLine=null,lastSave=0,expectedSource='';
const fmt=t=>{t=Math.floor(Math.max(0,t||0));return (t>=3600?Math.floor(t/3600)+':':'')+String(Math.floor(t/60)%60).padStart(t>=3600?2:1,'0')+':'+String(t%60).padStart(2,'0')};
const txt=(tag,cls,s)=>{let e=document.createElement(tag);e.className=cls;e.textContent=s;return e};
chs.forEach((c,i)=>{
 const opt=txt('option','',String(c.n).padStart(2,'0')+' · '+c.el+(c.audio?'':' · audio assente'));opt.value=i;opt.dir='auto';chapter.append(opt);
 const s=document.createElement('section');s.className='chapter';s.id='chapter-'+i;
 const h=txt('h2','',c.el);h.lang='ar';h.dir='rtl';const e=txt('div','eyebrow','الفصل '+String(c.n).padStart(2,'0'));e.lang='ar';e.dir='rtl';s.append(e,h);
 c.lines.forEach((l,j)=>{const p=document.createElement('p');p.id='line-'+i+'-'+j;p.lang='ar';p.dir='rtl';const el=txt('span','ru',l.el);el.lang='ar';el.dir='rtl';if(l.speaker&&!l.el.includes(':'))p.append(txt('span','speaker',l.speaker+': '));p.append(el);
  if(c.audio&&Number.isFinite(l.start)){p.tabIndex=0;p.setAttribute('role','button');const go=()=>load(i,Math.max(0,l.start-.30),true);p.addEventListener('click',go);p.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();go()}})}s.append(p);
 });s.append(txt('div','ornament','·  ·  ·'));reader.append(s);
});
seek.max=total;seek.disabled=total===0;$('duration').textContent=fmt(total);for(const id of ['back','next','stop','rate','follow'])$(id).disabled=total===0;
function localPos(){return pending===null?(audio.currentTime||0):pending}
function globalPos(){return chs[idx].start+(chs[idx].audio?localPos():0)}
function show(){
 const t=Math.min(total,globalPos());seek.value=t;$('current').textContent=fmt(t);chapter.value=idx;
 const lines=chs[idx].lines,tLocal=localPos();let j=chs[idx].audio?lines.findIndex(l=>Number.isFinite(l.start)&&tLocal>=l.start&&tLocal<l.end):-1;
 if(j<0&&chs[idx].audio)j=lines.findLastIndex(l=>Number.isFinite(l.start)&&l.start<=tLocal);
 const el=j>=0?$('line-'+idx+'-'+j):null;if(el!==lastLine){lastLine?.classList.remove('active-line');el?.classList.add('active-line');if(el&&$('follow').checked&&!audio.paused)el.scrollIntoView({block:'center',behavior:'smooth'});lastLine=el}
 if(Date.now()-lastSave>1200){save();lastSave=Date.now()}
}
function save(){try{localStorage.setItem(key,JSON.stringify({idx,t:localPos(),rate:Number($('rate').value),follow:$('follow').checked}))}catch(e){}}
function playNow(){if(!chs[idx].audio){$('status').textContent='Audio non disponibile per questo capitolo.';return}wantPlay=true;audio.play().catch(e=>{if(wantPlay&&e.name!=='AbortError'){$('status').textContent='Premi Avvia per continuare.';wantPlay=false}})}
function load(i,t=0,play=false){
 if(i<0||i>=chs.length)return;const c=chs[i],old=idx;idx=i;wantPlay=play&&!!c.audio;chapter.value=i;const disabled=!c.audio;document.body.dataset.arAudio=disabled?'missing':'ready';
 $('play').disabled=disabled;
 if(disabled){audio.pause();audio.removeAttribute('src');audio.load();expectedSource='';pending=0;$('status').textContent='Audio non disponibile per questo capitolo.';$('play').textContent='▶ Avvia';show();save();return}
 t=Math.max(0,Math.min(c.duration-.05,t));
 if(i!==old||!audio.getAttribute('src')){pending=t;expectedSource=new URL(c.audio,location.href).href;audio.pause();audio.src=c.audio;audio.load();if(play)playNow()}
 else if(audio.readyState>=1){pending=null;audio.currentTime=Math.min(t,Math.max(0,audio.duration-.05));if(play&&audio.paused)playNow();else if(!play&&!audio.paused)audio.pause()}
 else{pending=t;if(play)playNow()}
 $('status').textContent='';show();save();
}
function jump(t,play=!audio.paused||wantPlay){if(!total)return;t=Math.max(0,Math.min(total-.05,t));const i=chs.findLastIndex(c=>c.audio&&c.start<=t);if(i>=0)load(i,t-chs[i].start,play)}
audio.addEventListener('loadedmetadata',()=>{if(audio.currentSrc!==expectedSource)return;if(pending!==null){let t=pending;pending=null;audio.currentTime=Math.min(t,Math.max(0,audio.duration-.05))}audio.playbackRate=Number($('rate').value);if(wantPlay&&audio.paused)playNow();show()});
audio.addEventListener('timeupdate',show);audio.addEventListener('play',()=>{$('play').textContent='Ⅱ Pausa';$('status').textContent=''});audio.addEventListener('pause',()=>{$('play').textContent='▶ Avvia';save()});
audio.addEventListener('ended',()=>{if(idx<chs.length-1){load(idx+1,0,true);if($('follow').checked)$('chapter-'+idx).scrollIntoView({block:'start'})}else{wantPlay=false;save();$('status').textContent='Fine del romanzo.'}});
audio.addEventListener('error',()=>{if(expectedSource)$('status').textContent='Audio non disponibile per questo capitolo.'});
$('play').onclick=()=>{if(!audio.paused){wantPlay=false;audio.pause()}else if(audio.ended&&idx===chs.length-1)load(0,0,true);else playNow()};
$('back').onclick=()=>jump(globalPos()-10,!audio.paused||wantPlay);$('next').onclick=()=>jump(globalPos()+10,!audio.paused||wantPlay);
$('stop').onclick=()=>{wantPlay=false;audio.pause();load(0,0,false);$('chapter-0').scrollIntoView({block:'start'})};
seek.oninput=()=>jump(Number(seek.value),!audio.paused||wantPlay);chapter.onchange=()=>{const i=Number(chapter.value);load(i,0,!audio.paused||wantPlay);$('chapter-'+i).scrollIntoView({block:'start'})};
$('rate').onchange=()=>{audio.playbackRate=Number($('rate').value);save()};$('follow').onchange=save;window.addEventListener('pagehide',save);
let old={};try{old=JSON.parse(localStorage.getItem(key)||'{}')}catch(e){}if([.75,.9,1,1.15,1.3].includes(old.rate))$('rate').value=old.rate;$('follow').checked=!!old.follow;load(Number.isInteger(old.idx)?Math.max(0,Math.min(chs.length-1,old.idx)):0,Number.isFinite(old.t)?old.t:0,false);
})();
