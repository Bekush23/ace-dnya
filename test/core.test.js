const test=require('node:test'),A=require('node:assert/strict');
const C=require('../src/core.js'),D=require('../data/db.json');
const P=D.players, q=t=>{const x=D.prompts.find(p=>p.t.ru.includes(t));A.ok(x,t);return x}, m=(s,p,u)=>C.match(s,P,p.a,u);
const win=q('который выигрывал мейджор'), navi=q('за NAVI'), dk=q('из Дании'), falc=q('в одной команде с karrigan');
test('leet, регистр, символы',()=>{for(const s of['s1mple','simple',' S1MPLE ','dev1ce','device','NBK','get right','GeT_RiGhT']){A.equal(m(s,win).status,'ok',s)}});
test('кириллица',()=>{for(const [s,n] of Object.entries({'симпл':'s1mple','донк':'donk','нико':'NiKo','монеси':'m0NESY','зайву':'ZywOo','девайс':'device','карриган':'karrigan','фоллен':'FalleN','колдзера':'coldzera','электроник':'electroNic','ропз':'ropz','бумыч':'Boombl4','зевс':'Zeus','дося':'Dosia'})){const r=m(s,win);A.equal(r.status,'ok',s);A.equal(P[r.i].n,n)}});
test('все псевдонимы ведут к реальным игрокам',()=>{const src=require('fs').readFileSync(__dirname+'/../src/core.js','utf8');const al=eval('({'+src.match(/ALIAS = \{([\s\S]*?)\};/)[1]+'})');for(const [k,v] of Object.entries(al))A.ok(P.some(p=>C.norm(p.n)===C.norm(v)),k+'→'+v)});
test('опечатки',()=>{for(const s of['karigan','olofmiester','simplle','electronci']){const r=m(s,win);A.equal(r.status,'ok',s);A.ok(r.fuzzy)}});
test('одинаковые ники: берём подходящего',()=>{const r=m('niko',win);A.equal(P[r.i].w>0,true);const d=m('niko',dk);A.equal(d.status,'ok');A.notEqual(d.i,r.i)});
test('другой реальный игрок не превращается в верный',()=>{const r=m('nico',win);A.equal(r.status,'wrong');A.equal(P[r.i].n,'Nico')});
test('повтор, неизвестный, пустой',()=>{const r=m('s1mple',navi);A.equal(m('s1mple',navi,[r.i]).status,'used');A.equal(m('qqqqqq',navi).status,'unknown');A.equal(m('  ',navi).status,'empty');A.equal(m('donk',navi).status,'wrong')});
test('каждый верный ответ каждого задания засчитывается',()=>{for(const x of D.prompts)for(const [i] of x.a)A.equal(m(P[i].n,x).status,'ok',x.t.ru+': '+P[i].n)});
test('день меняется в полночь по Москве',()=>{const t=Date.parse('2026-12-25T00:00:00+03:00');A.equal(C.dayIndex(t),1);A.equal(C.dayIndex(t-1),0);A.equal(C.dayIndex(t+864e5),2);A.equal(C.nextDayAt(t+5),t+864e5)});
test('7 разных заданий, без повторов 15 дней',()=>{for(let s=1;s<200;s+=15){const seen=[];for(let d=s;d<s+15;d++){const x=C.dailySet(d,D.prompts,D.past);A.equal(new Set(x).size,7);seen.push(...x)}if(s===16)A.equal(new Set(seen).size,105)}A.deepEqual(C.dailySet(5,D.prompts,D.past),C.dailySet(5,D.prompts,D.past))});
test('очки, серия, карточка',()=>{A.deepEqual([0,1,2,3].map(t=>C.score(t,false)),[0,10,25,50]);A.equal(C.score(3,true),100);A.equal(C.streak([1,2,3],3),3);A.equal(C.streak([1,2,3],4),3);A.equal(C.streak([1,2,3],5),0);const s=C.shareText(1,[3,2,1,0,1,1,1].map((tier,i)=>({tier,dbl:i==0})));A.ok(s.includes('165 из 400'));A.ok(!/s1mple/.test(s))});
// --- полная база
test('другие ники игрока засчитываются',()=>{let n=0;for(const x of D.prompts)for(const [i] of x.a)for(const a of P[i].a||[]){const r=m(a,x);A.notEqual(r.status,'unknown',a+' → '+P[i].n);n++}A.ok(n>1000)});
const typos=s=>{const o=[];for(let i=1;i<s.length;i++){o.push(s.slice(0,i)+s.slice(i+1));o.push(s.slice(0,i)+'q'+s.slice(i+1));if(i<s.length-1)o.push(s.slice(0,i)+s[i+1]+s[i]+s.slice(i+2))}return o};
test('опечатка не превращает игрока в другого',()=>{const all=[P.map((_,i)=>[i,1])][0];let ok=0,ask=0;
 for(let i=0;i<P.length;i+=11){const k=C.norm(P[i].n);if(k.length<5||/[^a-z0-9]/.test(k))continue;for(const t of typos(k)){const r=C.match(t,P,all);if(r.status==='ok'&&r.fuzzy){A.equal(C.norm(P[r.i].n)===k||(P[r.i].a||[]).some(a=>C.norm(a)===k),true,t+': '+P[i].n+' → '+P[r.i].n);ok++}else if(r.status==='unsure'){A.ok(r.list.length>1);ask++}}}
 A.ok(ok>1000&&ask>50,ok+'/'+ask)});
test('похожие ники: просим уточнить, даже если подходит только один',()=>{let n=0;for(const x of D.prompts.slice(0,40))for(const [i] of x.a.slice(0,5)){const k=C.norm(P[i].n);if(k.length<5)continue;for(const t of typos(k).slice(0,4)){const r=m(t,x);if(r.status==='ok'&&r.fuzzy)A.equal(C.norm(P[r.i].n),C.norm(P[i].n));if(r.status==='unsure')n++}}A.ok(n>0)});
// --- только CS:GO и CS2
const F=require('../data/players_full.json'),CUT='2012-08-21';
test('в базе нет команд, турниров и дат до выхода CS:GO',()=>{for(const e of F.events)A.ok(e.d>=CUT,e.e);
 for(const p of F.players){for(const t of p.teams)for(const d of [t.f,t.to])if(d)A.ok(d>=CUT,p.page+': '+t.t+' '+d);for(const e of [...p.stier,...p.majors])A.ok(e.d>=CUT,p.page+': '+e.e);if(p.years.length)A.ok(p.years[0]>=2012);A.ok(!p.games.some(g=>g!=='csgo'&&g!=='cs2'));A.ok(p.teams.length+p.stier.length+p.majors.length>0,p.page)}
 A.ok(D.players.length===F.players.length)});
test('в заданиях нет 1.6, Source и лет до 2012',()=>{for(const x of D.prompts){A.ok(!/1\.6|source/i.test(x.t.ru+x.t.en),x.t);for(const y of x.t.ru.match(/\b(19|20)\d\d\b/g)||[])A.ok(+y>=2012,x.t)}});
test('f0rest: NIP да, SK Gaming нет; NEO: Virtus.pro да',()=>{const nip=q('играл за Ninjas in Pyjamas в CS:GO'),sk=q('играл за SK Gaming в CS:GO'),vp=q('играл за Virtus.pro (или Outsiders) в CS:GO');
 A.equal(m('f0rest',nip).status,'ok');A.equal(m('форест',nip).status,'ok');A.equal(m('f0rest',sk).status,'wrong');
 const n=m('NEO',vp);A.equal(n.status,'ok');A.ok((P[n.i].m||0)>=10);for(const x of D.prompts)if(x.t.ru.includes('SK Gaming'))A.notEqual(m('f0rest',x).status,'ok',x.t)});

// --- редкость и порядок дней
const act=D.prompts.filter(p=>!p.z),star=n=>P.filter(p=>p.n===n).sort((a,b)=>(b.f||0)-(a.f||0))[0];
test('известный игрок нигде не эйс: общий порог, победители мейджоров, звёзды последних лет',()=>{const ace=new Set(D.prompts.flatMap(x=>x.a.filter(y=>y[1]===3).map(y=>y[0])));
 for(const i of ace){A.ok(P[i].f<=20,P[i].n+P[i].f);A.ok(!P[i].w,P[i].n+' выигрывал мейджор')}for(const n of['device','apEX','donk','iM','jL','flameZ','mezii','w0nderful','kyousuke','torzsi','Spinx','xertioN','Jimpphat','YEKINDAR','molodoy','910','nota','xelex'].filter(star))if(n!=='nota')A.ok(!ace.has(P.indexOf(star(n))),n)});
test('в каждом задании дня есть все три редкости и минимум три эйса',()=>{A.ok(act.length>=250);for(const x of act){A.deepEqual([...new Set(x.a.map(y=>y[1]))].sort(),[1,2,3],x.t.ru);A.ok(x.a.filter(y=>y[1]===3).length>=3,x.t.ru)}});
test('прошедшие дни не изменились, снятые задания больше не выпадают',()=>{A.ok(D.past.length>=2);D.past.forEach((x,i)=>A.deepEqual(C.dailySet(i+1,D.prompts,D.past),x));A.deepEqual(D.past[0],['3qols','xoqyy','5q9nm','p1faj','81lf1','ee572','07p88']);A.deepEqual(D.past[1],['bozxw','8bkpn','x8ry0','lm0pe','8odcs','nl33a','qn3og']);
 const off=new Set(D.prompts.filter(p=>p.z).map(p=>p.id)),was=new Set(D.past.flat());for(let d=D.past.length+1;d<400;d++)for(const i of C.dailySet(d,D.prompts,D.past)){A.ok(!off.has(i));if(d<14)A.ok(!was.has(i),'повтор на день '+d)}});
test('из тёзок в задании берётся самый известный',()=>{for(const x of act.slice(0,80))for(const [i] of x.a){const r=m(P[i].n,x);A.ok((P[r.i].f||0)>=P[i].f||C.norm(P[r.i].n)!==C.norm(P[i].n))}});
