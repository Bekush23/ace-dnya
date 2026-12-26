/* Экран «Трансферы». Вставляется в общий скрипт страницы: S, tr, el, put, show и поле ника оттуда. Правила в src/transfers.js.
   S.tf: {days: {день: партия}, arc: {день архива: партия}}; тренировка нигде не хранится. Ник загаданного до конца партии на экран не попадает */
const TB=transBase(DB,TX);
let TF=null,tfEnd=0;                                       // TF: {kind: 'day'|'arc'|'train', day, x: партия}; tfEnd: таймер заставки в конце
const tfAll=()=>S.tf||={days:{},arc:{}};
const tfGood=x=>x&&TB.has(x.t)?x:undefined;
const tfNew=t=>({t,n:TB.career(t).length,...(TB.free(t)&&{s:TB.free(t)}),g:[]});
const tfRes=x=>x&&transDone(x)?tr('pts',{n:transScore(x)}):'';
function tfStart(kind,day,x){const c=TB.career(x.t).length;if(!transDone(x)&&(x.n!==c||!x.g.length))x=Object.assign(x,tfNew(x.t));      // в новой базе у игрока стало больше команд: партия сначала
 TF={kind,day,x};S.dev||='local';clearTimeout(tfEnd);acting=false;$('tfbox').hidden=true;off();stop();word('');show('trans');tfDraw();scrollTo(0,0);if(!transDone(x)&&matchMedia('(hover:hover) and (pointer:fine)').matches)$('tq').focus({preventScroll:true})}
const tfPast=d=>moreSteps(tfGood(S.tf?.days[d]),tfGood(S.tf?.arc[d]));
function tfOpen(kind,day){const o=tfAll(),fresh=()=>tfNew(transTarget(day,TX));let x;
 if(kind==='day')x=tfGood(o.days[day])||(o.days[day]=fresh());else{x=tfPast(day)||fresh();if(!transDone(x))x=o.arc[day]={...x,g:[...x.g]}}tfStart(kind,day,x)}
const tfTrain=()=>{const d=dayIndex(Date.now()),near=new Set(Array.from({length:WEEK+2},(_,i)=>transTarget(d-WEEK+i,TX))),free=TX.order.filter(t=>!near.has(t)&&TB.has(t)&&t!==TF?.x.t);tfStart('train',d,tfNew(free[Math.floor(Math.random()*free.length)]))};
const tfPart=x=>!!x&&x.g.length>0&&!transDone(x);
const TRANSMODE={sfx:'-trans',play:()=>tfOpen('day',dayIndex(Date.now())),train:tfTrain,open:d=>tfOpen('arc',d),
 stat(d){const x=tfGood(S.tf?.days[d]),days=S.tf?.days||{};return{done:tfRes(x),part:tfPart(x),streak:streak(Object.keys(days).filter(k=>transDone(days[k])).map(Number),d)}},
 past(d){const x=tfPast(d);return{done:tfRes(x),part:tfPart(x)}}};

/* ---------- маршрут ---------- */
/* места точек. Узкий экран: сверху вниз. Широкий: слева направо, вторая строка назад. Последняя точка - сам игрок */
function tfPlaces(n,w){if(w<700){const jog=[0,13,4,16,7];return{wide:false,h:n*43+14,p:Array.from({length:n},(_,i)=>[20+jog[i%5],26+i*43])}}
 const cols=n>6?Math.ceil(n/2):n,cw=w/cols;return{wide:true,cw,h:n>6?316:176,p:Array.from({length:n},(_,i)=>{const r=Math.floor(i/cols),c=i%cols;return[((r?cols-1-c:c)+.5)*cw,46+r*146+(i%2)*16]})}}
const tfLine=(a,b,cw)=>{const [x,y]=a,[u,v]=b;if(cw&&Math.abs(x-u)<40)return`M${x} ${y}C${x+cw*.62} ${y} ${u+cw*.62} ${v} ${u} ${v}`;if(!cw){const m=(y+v)/2;return`M${x} ${y}C${x} ${m} ${u} ${m} ${u} ${v}`}const m=(x+u)/2;return`M${x} ${y}C${m} ${y} ${m} ${v} ${u} ${v}`};
const TFST=['','tf.loan','tf.sub','tf.try','tf.bench'];
const tfNick=x=>nick(x.w?x.g[x.g.length-1]:x.t);
/* fresh: номер точки, которая только что открылась; run: зелёная вспышка по всему маршруту */
function tfMap(fresh,run){const x=TF.x,C=TB.career(x.t),done=transDone(x),open=done?C.length:transOpen(x),M=$('tfmap'),n=C.length+1,{p,h,wide,cw}=tfPlaces(n,M.clientWidth||328),R=$('tfroute'),V=$('tfsvg');
 M.style.height=h+'px';M.classList.toggle('wide',wide);M.classList.toggle('won',!!x.w);V.setAttribute('viewBox',`0 0 ${M.clientWidth||328} ${h}`);
 let s='';for(let i=1;i<n;i++){const on=i<open||done&&i===open;s+=`<path pathLength="1" class="${on?'on':'off'}${i===fresh?' new':''}${run?' lit':''}" style="--n:${i};--m:${n}" d="${tfLine(p[i-1],p[i],cw)}"/>`}
 if(run)s+=`<path pathLength="1" class="run" d="${p.slice(1).map((q,i)=>tfLine(p[i],q,cw).replace(i?/^M[^C]*/:'','')).join('')}"/>`;V.innerHTML=s;
 R.textContent='';p.forEach(([a,b],i)=>{const last=i===n-1,on=i<open||last&&done,li=el('li',(on?'on':'off')+(i<x.s?' free':'')+(last?' end':'')+(i===fresh?' new':'')+(run?' lit':'')),c=C[i];li.style.setProperty('--n',i);li.style.setProperty('--m',n);li.style.left=a+'px';li.style.top=b+'px';if(wide)li.style.setProperty('--cw',cw+'px');
  li.append(el('i','',last||i<x.s?'':on?''+(i+1-(x.s||0)):'?'));const t=el('div');
  if(last){if(done)t.append(el('b',x.w?'won':'',tfNick(x)));else t.append(el('span','sr',tr('tf.who')))}
  else if(on){t.append(el('b','',c.team),el('small','',transYears(c.y)+(c.st?', '+tr(TFST[c.st]):'')))}else t.append(el('span','sr',tr('tf.shut')));
  li.append(t);R.append(li)})}
function tfDraw(fresh,run){const {x,kind,day}=TF,{k,m}=transPaid(x),done=transDone(x),open=transOpen(x),h=transHints(x),i=SB.ix.get(x.t);
 $('tfh').textContent=tr('tf.name');$('tftry').textContent=(kind==='train'?tr('train'):tr(kind==='arc'?'day.arc':'day',{n:day}))+(done?'':'. '+tr(open<x.n?'tf.open':'tf.all',{k,n:m}));after('trans','trans',done,kind==='train');
 $('tff').hidden=$('tfrow').hidden=done;TP.list([]);if(!done){put('tfnext',open<x.n?'tf.next':h<2?'tf.hint':'tf.giveup');$('tfpts').textContent=tr('tf.worth',{n:transPoints(k,m)})}
 const K=$('tfclue'),row=(k,v)=>{const li=el('li','',tr(k)+' ');li.append(el('b','',v));K.append(li)};K.textContent='';if(!done){if(h>0)row('tf.land',two(SB.lands[SB.facts(i).land]));if(h>1)row('tf.letter',[...nick(x.t)][0].toUpperCase());if(h>1)K.append(el('li','last',tr('tf.last')))}
 const L=$('tfused');L.textContent='';x.g.forEach((q,k)=>{if(!q||x.w&&k===x.g.length-1)return;const f=transCheck(TB,{...x,w:0,g:x.g.slice(0,k)},q)==='fits',li=el('li',f?'fits':'');li.innerHTML=sign(f?1:0);li.append(el('b','',nick(q)),el('span','',tr(f?'tf.fits':'tf.miss')));L.prepend(li)});
 tfMap(fresh,run);$('tfres').hidden=!done||acting;if(done)tfResult()}
function tfResult(){const x=TF.x,p=DB.players[SB.ix.get(x.w?x.g[x.g.length-1]:x.t)],f=SB.facts(SB.ix.get(p.id)),C=$('tfcard');
 $('tfrt').textContent=x.w?tr('tf.win',{n:transScore(x)}):tr('tf.lose',{nick:p.n});C.textContent='';C.append(el('b','',p.n));if(x.nw)C.append(el('span','newp',tr('new')));
 C.append(el('p','',[two(SB.lands[f.land]),transResult(x).replace(/^\p{Ll}/u,c=>c.toUpperCase())].join('. ')+'.'));if(x.w&&p.id!==x.t)C.append(el('p','',tr('tf.twin')));C.append(bug(tr('tf.name')+' №'+TF.day,p.n));
 put('tfshare','pic.share');$('tfshare').hidden=TF.kind==='train';$('tfmore').hidden=TF.kind!=='train';if(!$('tfbox').hidden)$('tfbox').value=tfShareText();tfFacts()}
function tfFacts(){if(!TF||$('trans').hidden||!transDone(TF.x))return;const now=Date.now(),l=nextDayAt(now)-now,n=TRANSMODE.stat(dayIndex(now)).streak;
 $('tffacts').textContent=TF.kind==='day'&&n?tr('sm.next',{streak:tr('streak',{n}),h:Math.floor(l/36e5),m:Math.floor(l/6e4)%60}):tr('sm.noday')}
function tfNote(k,p,bad){const m=$('tfmsg');m.textContent=k?tr(k,p):'';m.classList.toggle('bad',!!bad);m.classList.toggle('near',k==='tf.note.fits')}

/* ---------- ход ---------- */
const tfUsed=()=>TF.x.g.filter(Boolean).map(p=>SB.ix.get(p)).filter(i=>i!=null);
/* q: номер названного или 0, если просто открыта следующая команда */
function tfStep(q){const x=TF.x;if(acting||transDone(x))return;const r=q?transCheck(TB,x,q):'miss',was=transOpen(x);x.g.push(q);if(r==='win'){x.w=1;if(collect(S.col,S.dev,q,transTier(transScore(x))))x.nw=1}
 $('tq').value='';const touch=matchMedia('(pointer:coarse)').matches;if(touch)$('tq').blur();save();
 if(transDone(x))return tfFinish();tfNote(q?r==='fits'?'tf.note.fits':'tf.note.miss':'',{nick:q?nick(q):''},r==='miss');const now=transOpen(x);tfDraw(now>was?now-1:-1);snd.play(now>was?'clank':'shell');
 if(now>was&&touch)$('tfroute').children[now-1].scrollIntoView({block:'nearest',behavior:'smooth'});if(!touch)$('tq').focus({preventScroll:true})}
function tfFinish(){const at=TF,x=TF.x,won=!!x.w,ms=won?1500:500;$('tq').blur();tfNote('');acting=true;tfDraw(-1,won);if(won){snd.play('shot');snd.play('ace',0,.9);tfGold=setTimeout(()=>{if(TF===at&&!$('trans').hidden)gold(1)},1100)}else snd.play('fall');
 tfEnd=setTimeout(()=>{acting=false;if(TF!==at||$('trans').hidden)return;$('tfres').hidden=false;$('tfres').scrollIntoView({block:'nearest',behavior:'smooth'})},ms)}
let tfGold=0;
const TP=picker({f:'tff',q:'tq',l:'tl',used:tfUsed,guess:i=>{const p=DB.players[i];if(TF.x.g.includes(p.id)){TP.list([]);$('tq').select();return TP.shake('sm.used',{nick:p.n})}tfStep(p.id)},note:tfNote});
$('tfnext').onclick=()=>tfStep(0);
const tfShareText=()=>transText(TF.day,TF.x,pub()?location.origin+location.pathname:'');
$('tfshare').onclick=()=>shareOut(tfShareText(),'tfbox','tfshare');$('tfmore').onclick=tfTrain;
new ResizeObserver(()=>{const w=$('tfmap').clientWidth;if(TF&&w&&!$('trans').hidden&&w!==tfW){tfW=w;tfMap(-1)}}).observe($('tfmap'));let tfW=0;
