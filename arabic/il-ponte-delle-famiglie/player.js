/* Egyptian Arabic course player: same controls and storage conventions as Languages 2.7.
   Audio streams original MP3 directly; no decode-and-slice at each click. */
(()=>{'use strict';
const $=id=>document.getElementById(id), A=new Audio();
A.preload='metadata'; A.preservesPitch=true;
const tabs=['storia','blocchi','palestra','missione'];
const names={storia:'Storia',blocchi:'Blocchi',palestra:'Palestra',missione:'Missione'};
const hint={storia:'Ascolta prima al buio; leggi solo dopo. Tocca una battuta per ascoltarla e ripeterla.',blocchi:'Richiama e ripeti. Usa i numeri per creare un gruppo di frasi e ripeterlo.',palestra:'Ascolta e scegli A o B prima di leggere la risposta. Il primo tentativo resta nel taccuino.',missione:'Leggi la situazione, rispondi a voce durante la pausa e poi ascolta il modello. Mostra il modello soltanto dopo aver provato.'};
let memory={answers:{},mission:{},completed:null,textCompleted:null,review:{}};
try{memory={...memory,...JSON.parse(localStorage.getItem(KEY)||'{}')}}catch(e){}
const items=()=>D[tab]||[];
const cue=x=>Array.isArray(x?.c)&&x.c.length===2&&x.c.every(Number.isFinite)&&x.c[1]>x.c[0]?x.c:null;
const segmented=()=>!!FILES[tab]?.segmented;
const available=()=>!!FILES[tab]?.src;
const initial=new URLSearchParams(location.search).get('tab');
let tab=tabs.includes(initial)&&D[initial]?.length?initial:'storia',selected=new Set(),queue=[],pos=0,round=1,reps=0,active=-1,mode='idle',playing=false,waitId=0,pending=null,due=0,left=0,shadow=false,twice=false,blind=tab==='storia'||tab==='palestra'||tab==='missione',showTr=true,showIt=true,gen=0;
const toggle=(id,on)=>$(id).setAttribute('aria-pressed',String(on));
const status=s=>$('status').textContent=s;
const fmt=t=>Number.isFinite(t)?Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0'):'0:00';
const fullAudio=()=>tabs.every(t=>D[t]?.length&&FILES[t]?.src&&FILES[t]?.segmented);
const choice=x=>{if(Array.isArray(x.quiz?.options)&&Number.isInteger(x.quiz.answer)&&x.quiz.answer>=0&&x.quiz.answer<x.quiz.options.length)return {choices:x.quiz.options,correct:x.quiz.answer};if(Array.isArray(x.choices)&&Number.isInteger(x.correct))return {choices:x.choices,correct:x.correct};return null};
function save(){try{localStorage.setItem(KEY,JSON.stringify(memory))}catch(e){}renderProgress()}
function renderProgress(){
 const P=$('progress'),open=P.querySelector('details')?.open||false;
 const exams=(D.palestra||[]).map(choice),good=Object.entries(memory.answers).filter(([i,v])=>exams[i]?.correct===v).length;
 const count=exams.filter(Boolean).length,missionTotal=(D.missione||[]).filter(x=>x.who==='Modello'||x.answer).length,m=Object.values(memory.mission).filter(v=>v===true).length;
 P.innerHTML='<details><summary>Il tuo taccuino'+(count?(FILES.palestra?.src?' · Palestra '+good+'/'+count:' · Palestra: copioni'):'')+(missionTotal?' · Missione '+m+'/'+missionTotal:'')+(memory.completed?' · Completato':memory.textCompleted?' · Studio testuale completato':'')+'</summary><p>Le scelte al primo tentativo restano in questo browser. Conferma tu la riuscita della prova orale. Ripasso consigliato dopo 1, 3, 7, 14 e 30 giorni.</p><button id="finish">'+(fullAudio()?'Segna lezione completata':'Segna studio testuale completato')+'</button> <button id="resetQuiz">Ricomincia verifica</button><div id="reviewDays"></div></details>';
 P.querySelector('details').open=open;P.querySelector('#finish').onclick=()=>{if(fullAudio()){if(!memory.completed)memory.completed=new Date().toISOString()}else if(!memory.textCompleted)memory.textCompleted=new Date().toISOString();save()};
 P.querySelector('#resetQuiz').onclick=()=>{memory.answers={};memory.mission={};save();if(tab==='palestra'||tab==='missione')render()};
 if(memory.completed||memory.textCompleted){const root=P.querySelector('#reviewDays'),text={1:'Richiama tre blocchi senza leggere',3:'Riascolta due battute difficili',7:'Ripeti la missione con dati diversi',14:'Racconta la storia e dialoga liberamente',30:'Riutilizza i blocchi in una situazione nuova'};
 for(const delta of [1,3,7,14,30]){const day=new Date(memory.completed||memory.textCompleted);day.setDate(day.getDate()+delta);const l=document.createElement('label'),c=document.createElement('input');l.className='reviewitem';c.type='checkbox';c.checked=!!memory.review[delta];c.onchange=()=>{memory.review[delta]=c.checked;save()};l.append(c,document.createTextNode(day.toLocaleDateString('it-IT')+' · '+text[delta]));root.append(l)}}}
function mark(i){if(i===active)return;active=i;[...$('list').children].forEach((el,k)=>el.classList.toggle('active',k===i));if(i>=0&&playing){const target=$('list').children[i],b=target?.getBoundingClientRect(),p=document.querySelector('.player').getBoundingClientRect();if(b&&(b.top<p.bottom+10||b.bottom>innerHeight-35))target.scrollIntoView({block:'center',behavior:'smooth'})}}
function sync(t){const list=items();if(!segmented())return;let i=list.findIndex((x,k)=>t>=cue(x)[0]&&t<(cue(list[k+1])?.[0]??cue(x)[1]+1));if(i<0&&list.length&&t>=cue(list.at(-1))[1])i=list.length-1;mark(i)}
function showPlay(){$('play').textContent=playing?'❚❚ Pausa':(mode==='idle'?'▶ Avvia':'▶ Riprendi');$('play').disabled=!available()}
function clearWait(){clearTimeout(waitId);waitId=0;pending=null;left=0}
function stop(reset=true){gen++;playing=false;clearWait();A.pause();mode='idle';if(reset)try{A.currentTime=0}catch(e){}mark(-1);showPlay();status(selected.size?'Selezionate: '+[...selected].map(i=>i+1).join(', '):(!available()?'Audio non disponibile per questa sezione.':''))}
function pause(){playing=false;A.pause();if(pending){left=Math.max(0,due-performance.now());clearTimeout(waitId);waitId=0}showPlay()}
async function go(){const g=gen;A.defaultPlaybackRate=+$('rate').value;A.playbackRate=+$('rate').value;try{await A.play()}catch(e){if(g===gen){playing=false;showPlay();status('Il browser non ha avviato l’audio. Premi Avvia per riprovare.')}}}
function setwait(fn,ms){pending=fn;left=ms;due=performance.now()+ms;waitId=setTimeout(()=>{if(!playing)return;pending=null;waitId=0;fn()},ms)}
function resume(){playing=true;showPlay();if(pending){const fn=pending;setwait(fn,left)}else go()}
/* Keep up to 300 ms of silence before the selected phrase; protect exact onsets.
   Start only after seeking; direct MP3 avoids the old per-phrase WAV slicing. */
function beginLine(){clearWait();let k=queue[pos],x=items()[k],prev=items()[k-1];if(!cue(x))return stop(false);mark(k);
 const start=Math.max(0,prev?cue(prev)[1]+.025:0,cue(x)[0]-.30);
 const playLine=()=>{try{if(Math.abs(A.currentTime-start)>.015||A.seeking)A.currentTime=start}catch(e){}
  status('Giro '+round+' · frase '+(k+1)+(twice?' · ascolto '+(reps+1):''));go()};
 // Standalone production tasks have no spoken cue: allow a response BEFORE the model.
 // Repeating the same line twice does not schedule another pre-wait.
 if(tab==='missione'&&Number(x.prewait)>0&&reps===0){
  A.pause();status('Rispondi a voce…');setwait(playLine,Number(x.prewait)*1000);
 }else playLine()}
function step(){if(!playing)return;if(twice&&reps<1){reps++;beginLine();return}reps=0;if(pos<queue.length-1){pos++;beginLine();return}
 const n=+$('loops').value;if(mode==='single'||(n&&round>=n)){A.pause();playing=false;clearWait();mode='idle';showPlay();status('Completato · '+round+' giro/i');return}round++;pos=0;beginLine()}
function endLine(){if(!playing||pending)return;A.pause();const x=items()[queue[pos]],len=(cue(x)[1]-cue(x)[0])/A.playbackRate;let secs=Number(x.wait)||0;
 if(shadow)secs=Math.max(secs,tab==='missione'&&(x.q||x.prompt)?8:len+.6);
 if(secs>0&&!(twice&&reps===0)){status(tab==='missione'&&(x.q||x.prompt)?'Rispondi a voce…':'Ripeti a voce…');setwait(step,secs*1000)}else step()}
function build(){if(selected.size)return [...selected].sort((a,b)=>a-b);const a=+$('from').value,b=+$('to').value;return Array.from({length:Math.abs(b-a)+1},(_,i)=>Math.min(a,b)+i)}
function start(q=build(),single=false){if(!available())return;stop(false);playing=true;showPlay();if(!segmented()){mode='free';try{A.currentTime=0}catch(e){}go();return}if(!q.length)return stop(false);mode=single?'single':'queue';queue=q;pos=0;round=1;reps=0;
 // Arm the audio element silently during the activating click if a pre-wait precedes playback.
 // This keeps the actual answer silent and supports browsers requiring user gestures.
 if(tab==='missione'&&Number(items()[q[0]].prewait)>0){try{A.muted=true;const arm=A.play();A.pause();A.muted=false;arm?.catch(()=>{})}catch(e){A.muted=false}}
 beginLine()}
function seek(t){if(!available())return;gen++;clearWait();const d=A.duration;if(!Number.isFinite(d))return;mode='free';A.currentTime=Math.max(0,Math.min(d,t));sync(A.currentTime);if(playing)go();else showPlay()}
function tick(){if(Number.isFinite(A.duration)){$('seek').max=A.duration;$('seek').value=A.currentTime;$('current').textContent=fmt(A.currentTime);$('duration').textContent=fmt(A.duration)}
 if(playing&&!pending&&!A.seeking){if((mode==='queue'||mode==='single')&&queue.length){const k=queue[pos],x=items()[k],next=items()[k+1],c=cue(x),nc=cue(next);
 const contiguous=mode==='queue'&&!shadow&&!twice&&!Number(x.wait)&&pos+1<queue.length&&queue[pos+1]===k+1&&nc&&!Number(next?.prewait);
 if(contiguous){while(pos+1<queue.length&&queue[pos+1]===queue[pos]+1&&!Number(items()[queue[pos]].wait)&&!Number(items()[queue[pos+1]].prewait)&&A.currentTime>=cue(items()[queue[pos+1]])[0]){pos++;reps=0;mark(queue[pos]);status('Giro '+round+' · frase '+(queue[pos]+1))}}
 else{const end=nc?Math.min(nc[0]-.04,c[1]+.13):c[1]+.10;if(A.currentTime>=end)endLine()}}else if(mode==='free')sync(A.currentTime)}
 requestAnimationFrame(tick)}
A.onended=()=>{if(mode==='queue'||mode==='single')endLine();else{playing=false;mode='idle';showPlay()}};
A.onerror=()=>{if(!available())return;playing=false;showPlay();status('Audio non disponibile. Ricarica il modulo o verifica il collegamento al file MP3.')};
A.onloadedmetadata=()=>{$('seek').max=A.duration;$('duration').textContent=fmt(A.duration)};
function make(tag,cls,txt){let e=document.createElement(tag);if(cls)e.className=cls;if(txt)e.textContent=txt;return e}
function render(){
 document.body.dataset.arAudio=available()?'ready':'missing';
 stop(false);selected.clear();if(available()){A.src=FILES[tab].src;A.load()}else{A.removeAttribute('src');A.load()}
 $('current').textContent='0:00';$('duration').textContent='0:00';$('seek').value=0;active=-1;
 const L=$('list');L.innerHTML='';L.className='list'+(blind?' blind':'')+(!showTr?' notr':'')+(!showIt?' noit':'');
 items().forEach((x,i)=>{const li=make('li','line'+(x.hide?' hide':''));li.dataset.sp=x.sp||'';li.innerHTML='<button class="n" aria-pressed="false" aria-label="Seleziona frase '+(i+1)+'">'+(i+1)+'</button><div><div class="who" dir="auto"></div><div class="ru" lang="ar" dir="rtl"></div><div class="tr" dir="ltr"></div></div><div class="it" lang="it" dir="ltr"></div>';
 for(const k of ['who','tr','it'])li.querySelector('.'+k).textContent=x[k]||'';li.querySelector('.ru').textContent=x.el||x.ar||x.ru||'';
 const n=li.querySelector('button');n.disabled=!segmented();n.onclick=e=>{e.stopPropagation();selected.has(i)?selected.delete(i):selected.add(i);n.setAttribute('aria-pressed',String(selected.has(i)));$('clear').hidden=!selected.size;status('Selezionate: '+[...selected].sort((a,b)=>a-b).map(i=>i+1).join(', '))};
 li.onclick=()=>{if((x.hide||blind&&active===i)&&tab!=='palestra'&&!(tab==='missione'&&Number(x.prewait)>0))li.classList.toggle('peek');if(segmented())start([i],true)};
 if(tab==='palestra'){const q=make('div','quiz'),e=choice(x),feedback=make('div','feedback');
 if(x.q)q.append(make('div','prompt',x.q.split(/A\)/)[0].trim()));
 if(e&&!available()){const note=make('div','prompt','Audio non disponibile: fai leggere la battuta a un tutor senza mostrare il testo. Nessun punteggio d’ascolto registrato.');q.append(note);e.choices.forEach((v,j)=>{const b=make('div','prompt',String.fromCharCode(65+j)+') '+v);b.dir='auto';q.append(b)});const b=make('button','','Mostra la risposta');b.onclick=ev=>{ev.stopPropagation();li.classList.toggle('peek');b.textContent=li.classList.contains('peek')?'Nascondi risposta':'Mostra la risposta';feedback.textContent=li.classList.contains('peek')?'Risposta '+String.fromCharCode(65+e.correct)+'.':''};q.append(b,feedback)}
 else if(e){const btns=e.choices.map((v,j)=>{const b=make('button','',String.fromCharCode(65+j)+') '+v);b.onclick=ev=>{ev.stopPropagation();if(!(i in memory.answers))memory.answers[i]=j;btns.forEach(z=>z.classList.remove('good','bad'));b.classList.add(j===e.correct?'good':'bad');li.classList.add('peek');feedback.textContent=j===e.correct?'Corretto. Ripeti la frase a voce.':'Riascolta. Risposta '+String.fromCharCode(65+e.correct)+'.';save()};q.append(b);return b});q.append(feedback)}
 else if(x.q)q.append(make('div','prompt',x.q));li.append(q)}
 if(tab==='missione'){const q=make('div','quiz');if(x.q||x.prompt)q.append(make('div','prompt',x.q||x.prompt));if(x.who==='Modello'||x.answer||x.hide){const b=make('button','',x.who==='Modello'||x.answer?'Mostra una risposta possibile':'Mostra la battuta');b.onclick=ev=>{ev.stopPropagation();li.classList.toggle('peek');b.textContent=li.classList.contains('peek')?'Nascondi risposta':(x.who==='Modello'||x.answer?'Mostra una risposta possibile':'Mostra la battuta')};q.append(b)}
 if(x.who==='Modello'||x.answer){const l=document.createElement('label'),c=document.createElement('input');c.type='checkbox';c.checked=!!memory.mission[i];c.onchange=()=>{memory.mission[i]=c.checked;save()};l.onclick=ev=>ev.stopPropagation();l.append(c,document.createTextNode(' Ho risposto in modo comprensibile'));q.append(l);if(x.answer){const model=make('div','model',x.answer);if(/[\u0600-\u06ff]/.test(x.answer)){model.lang='ar';model.dir='rtl'}q.append(model)}}if(q.childNodes.length)li.append(q)}
 L.append(li)});
 for(const id of ['from','to']){$(id).innerHTML='';items().forEach((x,i)=>$(id).add(new Option(i+1,i)));$(id).disabled=!segmented()}
 $('to').value=Math.max(0,items().length-1);$('clear').hidden=true;
 for(const id of tabs){toggle(id,tab===id);$(id).disabled=!D[id]?.length;$(id).title=!D[id]?.length?'Sezione non presente nel materiale originale':!FILES[id]?.src?'Contenuto testuale; MP3 non presente':'';
 }
 for(const id of ['loops','shadow','twice','selectedPlay'])$(id).disabled=!segmented();
 for(const id of ['seek','back','next','rate','stop'])$(id).disabled=!available();
 $('tip').textContent=hint[tab]+(!available()?' Audio MP3 non disponibile: fai leggere il copione a un tutor.':!segmented()?' Traccia continua, senza marcatori per frase.':'');showPlay();renderProgress();status(available()?'Audio pronto dopo il caricamento':'Audio non disponibile per questa sezione.');
}
for(const t of tabs)$(t).onclick=()=>{tab=t;blind=t==='storia'||t==='palestra'||t==='missione';toggle('blind',blind);shadow=t==='missione';toggle('shadow',shadow);render()};
$('play').onclick=()=>{if(playing)pause();else if(mode==='idle')start();else resume()};
$('selectedPlay').onclick=()=>start();$('stop').onclick=()=>stop();$('back').onclick=()=>seek(A.currentTime-10);$('next').onclick=()=>seek(A.currentTime+10);$('seek').oninput=e=>seek(+e.target.value);
$('rate').onchange=()=>{A.playbackRate=+$('rate').value};$('clear').onclick=()=>{selected.clear();document.querySelectorAll('.n').forEach(b=>b.setAttribute('aria-pressed','false'));$('clear').hidden=true;status('')};$('shadow').onclick=()=>{shadow=!shadow;toggle('shadow',shadow)};$('twice').onclick=()=>{twice=!twice;toggle('twice',twice)};
$('blind').onclick=()=>{blind=!blind;toggle('blind',blind);$('list').classList.toggle('blind',blind)};$('tr').onclick=()=>{showTr=!showTr;toggle('tr',showTr);$('list').classList.toggle('notr',!showTr)};$('it').onclick=()=>{showIt=!showIt;toggle('it',showIt);$('list').classList.toggle('noit',!showIt)};
toggle('blind',blind);shadow=tab==='missione';toggle('shadow',shadow);
document.querySelector('.player details').open=false;
render();tick();
})();
