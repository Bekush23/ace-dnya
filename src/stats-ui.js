/* Общее для всех режимов: выход и кнопка «Назад» браузера, кнопки после партии, итог дня, статистика, «Ошибка в данных».
   Вставляется в общий скрипт страницы. Счёт и графики считает src/stats.js */

/* ---------- «Назад» в браузере ----------
   В истории две записи: 0 меню, 1 любой другой экран. «Назад» с экрана ведёт в меню, из меню уходит с сайта */
let deep=false,going=0,late=false;
const mark1=(f,v)=>{try{history[f]({ace:v},'')}catch{}};
function trail(home){if(home){if(!deep)return;deep=false;late=false;going=setTimeout(back0,600);try{history.back()}catch{}}
 else if(!deep){deep=true;if(going)late=true;else mark1('pushState',1)}}
function back0(){clearTimeout(going);going=0;if(late){late=false;mark1('pushState',1)}}
function trailStart(){deep=history.state?.ace===1;if(!deep)mark1('replaceState',0);try{history.scrollRestoration='manual'}catch{}
 addEventListener('popstate',e=>{const v=e.state?.ace;if(v===0){if(location.hash)unhash();Lang.address()}if(going)return back0();
  if(v===0){if(deep){deep=false;menu()}}else if(v===1){if(deep)menu();else{deep=true;trail(true)}}else{mark1('replaceState',1);deep=true}})}   // без пометки: в этой же вкладке открыли ссылку с вызовом

/* ---------- внутри режима: тренировка и архив, кнопки после партии ---------- */
const doneToday=()=>{const d=dayIndex(Date.now());return Object.keys(MODES).filter(id=>MODES[id].stat(d).done)};
/* следующий несыгранный сегодня режим по кругу; сам режим id последний; null: день закрыт */
const nextMode=id=>{const K=Object.keys(MODES),at=K.indexOf(id),D=doneToday();return[...K.slice(at+1),...K.slice(0,at+1)].find(k=>!D.includes(k))||null};
/* sec: экран; done: партия закончена; train: это была тренировка */
function after(id,sec,done,train){const S0=$(sec),t=nextMode(id);$('train'+MODES[id].sfx).hidden=done&&train;for(const e of S0.querySelectorAll('.after,.low'))e.hidden=!done;if(!done)return;
 for(const b of S0.querySelectorAll('.nxt')){b.textContent='';b.append(el('span','',tr(t?'next.mode':'de.open')));if(t)b.append(el('small','',tr({ace:'ace.name',smoke:'sm.name',trans:'tf.name'}[t])));b.onclick=()=>t?MODES[t].play():openDay()}}
function closeWeeks(){for(const id in MODES){$('week-'+id).hidden=true;$('arch-'+id).setAttribute('aria-expanded',false)}}
/* экран «7 раундов» до начала партии: правила, цена ответа, тренировка, архив */
function aceIntro(){off();stop();word('');idle();doors(.8);$('intro').append($('tools-ace'));show('intro');introText();scrollTo(0,0)}
function introText(){const d=dayIndex(Date.now());$('aceday').textContent=tr('day',{n:d});put('begin',MODES.ace.stat(d).part?'play.go':'begin');after('ace','intro',false)}

/* ---------- ошибка в данных ---------- */
function bug(task,who,text){const a=el('a','bug',tr('bug')),t=tr('bug.t',{task,nick:who||tr('none')}),b=[tr('bug.task',{task}),text,tr('bug.nick',{nick:who||tr('none')}),'',tr('bug.what'),'',tr('bug.src'),''].filter(x=>x!==undefined).join('\n');
 a.href='https://github.com/Bekush23/ace-dnya/issues/new?title='+encodeURIComponent(t)+'&body='+encodeURIComponent(b);a.target='_blank';a.rel='noopener';return a}

/* ---------- итог дня ---------- */
let DE=null;                                               // DE: {day, d: итог}
const dayDone=d=>{const r=S.days[d],s=smGood(S.sm?.days[d]),t=tfGood(S.tf?.days[d]);return r&&s&&t&&smokeDone(s)&&transDone(t)?[r,s,t]:null};
function openDay(){const day=dayIndex(Date.now()),x=dayDone(day);if(!x)return menu();DE={day,x};off();stop();word('');$('debox').hidden=true;$('depic').hidden=$('desave').hidden=true;show('dayend');dayDraw();scrollTo(0,0)}
function dayDraw(){const {day,x}=DE,d=DE.d=dayTotal(...x);$('deh').textContent=tr('de.h',{n:day});$('den').textContent=d.total;$('deof').textContent=tr('de.of');
 const L=$('derows');L.textContent='';for(const r of d.rows){const li=el('li'),c=el('span','cells');c.setAttribute('aria-hidden',true);c.innerHTML=r.cells.map(k=>`<i class="${k<0?'no':(r.id==='ace'?'t':'s')+k}"></i>`).join('');li.append(el('b','',r.name),el('span','',r.res),el('strong','',tr('pts',{n:r.pts})),c);L.append(li)}
 dayFacts();put('decopy','copy');if(!$('debox').hidden)$('debox').value=dayShare();dayPic()}
function dayFacts(){if($('dayend').hidden)return;const l=nextDayAt(Date.now())-Date.now();$('defacts').textContent=tr('de.next',{h:Math.floor(l/36e5),m:Math.floor(l/6e4)%60})}
const dayShare=()=>dayText(DE.day,DE.d,pub()?location.origin+location.pathname:'');
let dpic=null;
async function dayPic(){const at=DE,blob=await poster(at.day,({g,text,w,F,SP})=>{const n=text(''+at.d.total,64,960,'150px '+SP,THEME.main);text(tr('de.of'),64+n+26,954,'600 48px '+F,THEME.text);
  at.d.rows.forEach((r,i)=>{const y=1010+i*88,q=30;text(r.name,64,y+44,'800 38px '+F,THEME.text);text(r.res,w-64,y+44,'800 38px '+F,THEME.main,'right');r.cells.forEach((k,j)=>{const X=460+j*(q+8);g.beginPath();g.roundRect?g.roundRect(X,y+16,q,q,5):g.rect(X,y+16,q,q);if(k<0){g.strokeStyle=THEME.css.rim;g.lineWidth=2;g.stroke()}else{g.fillStyle=(r.id==='ace'?THEME.result:THEME.answer)[k];g.fill()}})})});
 if(DE!==at||!blob)return;if(dpic)URL.revokeObjectURL(dpic.url);dpic={url:URL.createObjectURL(blob),file:new File([blob],tr('de.file',{n:at.day})+'.png',{type:'image/png'})};$('depic').src=dpic.url;$('depic').alt=tr('de.alt',{n:at.day,sum:at.d.total});$('depic').hidden=$('desave').hidden=false}
$('deshare').onclick=async()=>{const t=dayShare();if(dpic&&navigator.canShare?.({files:[dpic.file]})&&matchMedia('(pointer:coarse)').matches)try{return await navigator.share({files:[dpic.file],text:t})}catch(e){if(e.name==='AbortError')return}shareOut(t,'debox','decopy')};
$('decopy').onclick=async()=>{$('debox').value=dayShare();$('debox').hidden=false;try{await navigator.clipboard.writeText($('debox').value);put('decopy','copied')}catch{$('debox').focus();$('debox').select();put('decopy','copy.hand')}};
$('desave').onclick=()=>{const a=document.createElement('a');a.href=dpic.url;a.download=dpic.file.name;a.click()};
$('daygo').onclick=openDay;

/* ---------- статистика ---------- */
function openStats(){off();stop();word('');show('stats');statsDraw();scrollTo(0,0)}
function statsDraw(){const Z=allStats(S,dayIndex(Date.now())),num=v=>new Intl.NumberFormat(Lang.cur,{maximumFractionDigits:1}).format(v),B=$('stbox');B.textContent='';
 const pts=v=>v==null?'–':num(v),tries=v=>v==null?'–':tr('of',{a:num(v),b:TRIES});
 for(const [id,name,f,best,avg] of[['ace','ace.name',pts,'st.best','st.avg'],['smoke','sm.name',tries,'st.best','st.avgw'],['trans','tf.name',pts,'st.best','st.avg']]){const z=Z[id],c=el('article','stat'),dl=el('dl');c.append(el('h3','',tr(name)));B.append(c);if(!z.n){c.append(el('p','',tr('st.none')));continue}
  const add=(k,v)=>{const d=el('div');d.append(el('dt','',tr(k)),el('dd','',v));dl.append(d)};add('st.n',''+z.n);if(id!=='ace')add('st.won',tr('of',{a:z.won,b:z.n}));add(best,f(z.best));add(avg,f(z.avg));add('st.now',''+z.now);add('st.max',''+z.max);c.append(dl);if(id==='ace')continue;
  const last=id==='smoke'?TRIES:Math.max(5,...Object.keys(z.bars).map(Number)),top=Math.max(...Object.values(z.bars)),ul=el('ul','chart');c.append(el('h4','',tr(id==='smoke'?'st.c1':'st.c2')),ul);
  for(const k of[...Array.from({length:last},(_,i)=>i+1),0]){const v=z.bars[k]||0,li=el('li',k?'':'x'),bar=el('i');bar.style.width=v?Math.max(3,86*v/top)+'%':'0';const w=el('span','col');w.append(bar,el('b','',''+v));li.append(el('span','k',k?''+k:tr('st.x')),w);ul.append(li)}}}
$('stat').onclick=openStats;
