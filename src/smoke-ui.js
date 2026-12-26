/* Экран «Кто в дыму?». Вставляется в общий скрипт страницы: S, tr, el, put, show и сцена A оттуда. Правила в src/smoke.js.
   S.sm: {days: {день: партия}, arc: {день архива: партия}}; тренировка SM.x нигде не хранится */
const SB=smokeBase(DB,SX);
let SM=null,smPick=[],smAt=-1;                             // SM: {kind: 'day'|'arc'|'train', day, x: партия}; smPick: варианты под полем
const smAll=()=>S.sm||={days:{},arc:{}};
const smGood=x=>x&&SB.has(x.t)?x:undefined;                     // игрока могли убрать из списка: тогда начинаем день заново
const smRes=x=>x&&smokeDone(x)?tr('of',{a:smokeWon(x)?x.g.length:'X',b:TRIES}):'';
function smStart(kind,day,x){SM={kind,day,x};S.dev||='local';smPick=[];$('smbox').hidden=true;off();stop();word('');show('smoke');smDraw();smScene(true);scrollTo(0,0);if(!smokeDone(x)&&matchMedia('(hover:hover) and (pointer:fine)').matches)$('sq').focus({preventScroll:true})}
/* день архива играется отдельно от S.sm.days: на серию он не влияет, даже если начат ещё в свой день */
const smPast=d=>moreGuesses(smGood(S.sm?.days[d]),smGood(S.sm?.arc[d]));
function smOpen(kind,day){const o=smAll(),fresh=()=>({t:smokeTarget(day,SX),g:[]});let x;
 if(kind==='day')x=smGood(o.days[day])||(o.days[day]=fresh());else{x=smPast(day)||fresh();if(!smokeDone(x))x=o.arc[day]={t:x.t,g:[...x.g]}}smStart(kind,day,x)}
const smTrain=()=>{const d=dayIndex(Date.now()),near=new Set(Array.from({length:WEEK+2},(_,i)=>smokeTarget(d-WEEK+i,SX))),free=SX.order.filter(t=>!near.has(t)&&SB.ix.has(t)&&t!==SM?.x.t);smStart('train',d,{t:free[Math.floor(Math.random()*free.length)],g:[]})};
const SMOKEMODE={sfx:'-smoke',play:()=>smOpen('day',dayIndex(Date.now())),train:smTrain,open:d=>smOpen('arc',d),
 stat(d){const x=smGood(S.sm?.days[d]),days=S.sm?.days||{};return{done:smRes(x),part:!!x&&x.g.length>0&&!smokeDone(x),streak:streak(Object.keys(days).filter(k=>smokeDone(days[k])).map(Number),d)}},
 past(d){const x=smPast(d);return{done:smRes(x),part:!!x&&x.g.length>0&&!smokeDone(x)}}};

/* ---------- рисуем ---------- */
const SIGN=['<path d="M7 7l10 10M17 7L7 17"/>','<path d="M4 10q4-5 8-1t8-1M4 17q4-5 8-1t8-1"/>','<path d="M5 13l5 5 9-11"/>'],sign=s=>`<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">${SIGN[s]}</svg>`;
const smSay=h=>h.k==='land'?h.v==null?tr('sm.nodata'):two(SB.lands[h.v]):h.k==='team'?h.v==null?tr('sm.nodata'):SB.teams[h.v]:h.k==='mate'?tr(h.v?'sm.yes':'sm.no'):h.k==='best'?h.v?tr(['sm.p1','sm.p2','sm.p3','sm.p4','sm.p5'][h.v-1]):tr('sm.never'):h.v==null?tr(h.k==='year'?'sm.never':'sm.nodata'):''+h.v;
const SMN={land:'sm.land',team:'sm.team',mate:'sm.mate',year:'sm.year',majors:'sm.majors',wins:'sm.wins',best:'sm.best',age:'sm.age'},SMS=['sm.s0','sm.s1','sm.s2'];
function smCard(p,n,fresh){const li=el('li','try'+(fresh?' fresh':'')),h=el('h3','',nick(p)),dl=el('dl');h.prepend(el('small','',n+'.'));li.append(h,dl);if(!SB.ix.has(p))return li;
 hints(SB,SB.ix.get(p),SB.ix.get(SM.x.t),SM.day).forEach((c,i)=>{const d=el('div',`${c.k} s${c.s}`),v=el('dd','',smSay(c));d.style.setProperty('--n',i);d.append(el('dt','',tr(SMN[c.k])),v);d.insertAdjacentHTML('beforeend',sign(c.s));
  if(c.d&&c.s<2){const a=el('span','',c.d>0?' ↑':' ↓');a.setAttribute('aria-hidden',true);v.append(a)}
  const say=el('span','sr',`, ${tr(SMS[c.s])}${c.d&&c.s<2?', '+tr(c.d>0?'sm.more':'sm.less'):''}`);v.append(say);dl.append(d)});return li}
function smDraw(fresh){const {x,kind,day}=SM,done=smokeDone(x),n=x.g.length;
 $('smh').textContent=tr('sm.name');$('smtry').textContent=(kind==='train'?tr('train'):tr(kind==='arc'?'day.arc':'day',{n:day}))+(done?'':'. '+tr('sm.try',{n:n+1,of:TRIES}));
 $('sf').hidden=done;if(done)smNote('');else if(!fresh)smNote(n?'':'sm.first');smList([]);
 const L=$('smlist');L.textContent='';x.g.forEach((p,i)=>L.prepend(smCard(p,i+1,fresh&&i===n-1)));
 const K=$('smkey');K.textContent='';[2,1,0].forEach(s=>{const li=el('li','key s'+s),i=el('i');i.innerHTML=sign(s);li.append(i,tr(SMS[s]));K.append(li)});for(const t of tr('sm.h'))K.append(el('li','',t));
 $('smres').hidden=!done||acting;if(done)smResult()}
function smResult(){const x=SM.x,i=SB.ix.get(x.t),p=DB.players[i],won=smokeWon(x),f=SB.facts(i),C=$('smcard'),dl=el('dl'),row=(k,v)=>dl.append(el('dt','',tr(k)),el('dd','',v)),as=(k,v)=>smSay({k,v});
 $('smrt').textContent=won?tr('sm.win',{n:x.g.length}):tr('sm.lose',{nick:p.n});C.textContent='';const b=el('b','',p.n);C.append(b);if(x.nw){const w=el('span','newp',tr('new'));C.append(w)}C.append(dl);
 row('sm.land',as('land',f.land));row('sm.team',as('team',f.team));row('sm.teams',[...new Set((p.t||[]).map(t=>DB.teams[t]))].join(', ')||p.i);row('sm.year',as('year',f.year));row('sm.majors',as('majors',f.majors));row('sm.wins',as('wins',f.wins));row('sm.best',as('best',f.best));row('sm.age',as('age',ageOn(f.born,SM.day)));
 put('smshare','pic.share');$('smshare').hidden=SM.kind==='train';$('smmore').className='big '+(SM.kind==='train'?'go':'quiet');put('smmore',SM.kind==='train'?'train.more':'train');if(!$('smbox').hidden)$('smbox').value=smShareText();smFacts()}
function smFacts(){if(!SM||$('smoke').hidden||!smokeDone(SM.x))return;const now=Date.now(),l=nextDayAt(now)-now,d=dayIndex(now),n=SMOKEMODE.stat(d).streak;
 $('smfacts').textContent=SM.kind==='day'&&n?tr('sm.next',{streak:tr('streak',{n}),h:Math.floor(l/36e5),m:Math.floor(l/6e4)%60}):tr('sm.noday')}
function smNote(k,p,bad){const m=$('smsg');m.textContent=k?tr(k,p):'';m.classList.toggle('bad',!!bad)}

/* ---------- дым ---------- */
const smThick=x=>1-.72*x.g.length/TRIES;                   // за 7 промахов редеет, но до конца партии не исчезает
function smFlat(q,name,won){$('fog').classList.add('on');$('fogc').style.opacity=q*.8;doors2d(1);word(name||'',won?3:null)}
function smScene(enter){const x=SM.x,done=smokeDone(x),q=done?.3:smThick(x),look=x.t%5;if(!A)return smFlat(done?0:q,done&&nick(x.t),smokeWon(x));
 if(enter){A.startRound();A.smoke(q,{look});if(done){A.play('unveil',{name:nick(x.t),win:smokeWon(x)});A.skip()}}else A.smoke(q)}
async function smEnd(){const x=SM.x,won=smokeWon(x),at=SM;$('sq').blur();scrollTo(0,0);if(!A){smFlat(0,nick(x.t),won);snd.play('smoke');if(won){snd.play('shot',0,.3);snd.play('ace',0,.4);gold()}return}
 acting=true;$('smres').hidden=true;const late=setTimeout(()=>A?.skip(),6e3);await A.play('unveil',{name:nick(x.t),win:won});clearTimeout(late);acting=false;if(SM===at&&!$('smoke').hidden)$('smres').hidden=false}

/* ---------- ввод ---------- */
const smHint=i=>{const f=SB.facts(i);return[f.land==null?'':two(SB.lands[f.land]),f.team==null?'':SB.teams[f.team]].filter(Boolean).join(', ')};
function smList(list){smPick=list;smAt=-1;const L=$('sl');L.textContent='';L.hidden=!list.length;$('sq').setAttribute('aria-expanded',!!list.length);$('sq').removeAttribute('aria-activedescendant');
 list.forEach((i,k)=>{const li=el('li');li.id='sl'+k;li.setAttribute('role','option');li.setAttribute('aria-selected',false);li.append(el('b','',DB.players[i].n),el('span','',smHint(i)));li.onpointerdown=e=>e.preventDefault();li.onclick=()=>smGuess(i);L.append(li)})}
const smMove=d=>{const n=smPick.length;if(!n)return;smAt=(smAt+d+(smAt<0&&d<0?1:0)+n)%n;[...$('sl').children].forEach((e,k)=>e.setAttribute('aria-selected',k===smAt));$('sq').setAttribute('aria-activedescendant','sl'+smAt)};
const smUsed=()=>SM.x.g.map(p=>SB.ix.get(p)).filter(i=>i!=null);
const smShake=(k,p)=>{smNote(k,p,true);$('sf').classList.remove('shake');void $('sf').offsetWidth;$('sf').classList.add('shake')};
function smGuess(i){const p=DB.players[i],x=SM.x;if(acting||smokeDone(x))return;if(x.g.includes(p.id)){smList([]);$('sq').select();return smShake('sm.used',{nick:p.n})}
 x.g.push(p.id);$('sq').value='';smNote('');const done=smokeDone(x);if(smokeWon(x)&&collect(S.col,S.dev,p.id,smokeTier(x.g.length)))x.nw=1;
 save();if(done)acting=!!A;smDraw(true);if(done)smEnd();else{smScene();$('sq').focus({preventScroll:true})}}
$('sq').oninput=()=>{smNote('');smList(suggest($('sq').value,DB,smUsed()))};
$('sq').onkeydown=e=>{if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();if($('sl').hidden)$('sq').oninput();smMove(e.key==='ArrowDown'?1:-1)}else if(e.key==='Escape')smList([])};
$('sq').onfocus=()=>{fit();if($('sq').value)$('sq').oninput()};$('sq').onblur=()=>{smList([]);setTimeout(fit,0)};
$('sf').onsubmit=e=>{e.preventDefault();if(smAt>=0)return smGuess(smPick[smAt]);const r=findPlayer($('sq').value,DB);
 if(r.status==='empty')return $('sq').focus();if(r.status==='ok')return smGuess(r.i);if(r.status==='unknown')return smShake('sm.unknown');
 const free=r.list.filter(i=>!smUsed().includes(i)).slice(0,6);if(!free.length)return smShake('sm.used',{nick:DB.players[r.list[0]].n});$('sq').focus();smList(free);smShake('sm.many')};

/* ---------- поделиться ---------- */
const smShareText=()=>smokeText(SM.day,SB,SM.x,pub()?location.origin+location.pathname:'');
$('smshare').onclick=async()=>{const t=smShareText();if(navigator.share&&matchMedia('(pointer:coarse)').matches)try{return await navigator.share({text:t})}catch(e){if(e.name==='AbortError')return}
 $('smbox').value=t;$('smbox').hidden=false;try{await navigator.clipboard.writeText(t);put('smshare','copied')}catch{$('smbox').focus();$('smbox').select();put('smshare','copy.hand')}};
$('smmore').onclick=smTrain;
