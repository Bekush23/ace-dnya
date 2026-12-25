const test=require('node:test'),A=require('node:assert/strict'),{execFileSync}=require('node:child_process');
const C=require('../src/core.js'),{upgrade}=require('../src/save.js'),DB=require('../data/db.json'),OLD=require('../data/legacy.json'),REG=require('../data/prompt_ids.json');
let n=0;const page=OLD.p.map(d=>n+=d),copy=x=>JSON.parse(JSON.stringify(x)),nick=(D,p)=>D.players.find(x=>x.id===p).n;
const oldRound=(q,k,dbl)=>{const x=DB.prompts.find(p=>p.id===OLD.q[q]);if(k<0)return{id:q,tier:0,i:null,dbl};const [i,t]=x.a[k];return{id:q,tier:t,i:page.indexOf(DB.players[i].id),dbl}};
const day=s=>[0,1,2,3,4,5,6].map(k=>oldRound(s+k*30,k===3?-1:k,k===2)),SAVE={v:OLD.v,days:{1:day(0),2:day(1),3:day(2)},cur:{day:4,ids:[5,40,80,120,160,200,240],r:[oldRound(5,0,false),oldRound(40,-1,true)],dbl:false,t0:123,rev:false}};
/* пересборка: игроки и задания переставлены, часть новая, одного игрока и одного задания больше нет */
function rebuild(gone,cut){const P=[...DB.players].reverse().filter(p=>p.id!==gone);P.splice(7,0,{id:9e6,n:'novichok'},{id:9e6+1,n:'novichok2'});const ix=new Map(P.map((p,i)=>[p.id,i]));
 return{players:P,prompts:[{id:'newww',t:'Новое',c:'g',a:[[7,1]]},...[...DB.prompts].reverse().filter(p=>p.id!==cut).map(p=>({...p,a:p.a.filter(([i])=>DB.players[i].id!==gone).map(([i,t])=>[ix.get(DB.players[i].id),t])}))]}}
test('id игроков и заданий не повторяются, реестр полный',()=>{A.equal(new Set(DB.players.map(p=>p.id)).size,DB.players.length);A.equal(new Set(DB.prompts.map(p=>p.id)).size,DB.prompts.length);
 for(const p of DB.prompts){A.match(p.id,/^[0-9a-z]{5}$/);A.match(REG[p.id],/^[a-z0-9_]+(:.+)?$/)}const F=require('../data/players_full.json').players,by=new Map(F.map(p=>[p.id,p]));for(const p of DB.players){const f=by.get(p.id);A.ok([f.nick,...f.alt,f.mkey?.[0]].includes(p.n),p.n+' / '+f.page)}});
test('старое сохранение переносится: дни, серия, очки, ники, текущая партия',()=>{const s=upgrade(copy(SAVE),DB,OLD);A.equal(s.f,2);A.equal(C.streak(Object.keys(s.days).map(Number),3),3);
 for(const d in SAVE.days)SAVE.days[d].forEach((o,k)=>{const x=s.days[d][k];A.deepEqual([x.tier,x.dbl],[o.tier,o.dbl]);A.ok(!x.old);const q=DB.prompts.find(p=>p.id===x.id);if(o.i==null)A.equal(x.p,null);else A.deepEqual(q.a.find(([i])=>DB.players[i].id===x.p)[1],o.tier)});
 A.equal(s.cur.r.length,2);A.equal(s.cur.t0,123);A.equal(s.cur.day,4);A.deepEqual(s.cur.ids,SAVE.cur.ids.map(i=>OLD.q[i]));A.deepEqual(upgrade(copy(s),DB,OLD),s)});
test('сохранение из ещё более старой базы: очки и серия целы, чужих ников нет',()=>{for(const v of[undefined,'deadbeef']){const s=upgrade({...copy(SAVE),v},DB,OLD);A.equal(Object.keys(s.days).length,3);A.equal(s.cur,null);s.days[1].forEach((x,k)=>{A.ok(x.old);A.equal(x.p,undefined);A.equal(x.tier,SAVE.days[1][k].tier)})}
 const m=copy(SAVE);m.days[1].forEach(x=>x.old=true);const s=upgrade(m,DB,OLD);A.ok(s.days[1].every(x=>x.old&&x.id===undefined));A.ok(s.days[2].every(x=>!x.old))});
test('после пересборки базы сохранение указывает на тех же игроков и задания',()=>{const s=upgrade(copy(SAVE),DB,OLD),D=rebuild(),z=upgrade(copy(s),D,OLD);A.deepEqual(z,s);A.notEqual(D.players[0].id,DB.players[0].id);
 for(const r of [...Object.values(z.days).flat(),...z.cur.r]){A.equal(D.prompts.find(p=>p.id===r.id).t.ru,DB.prompts.find(p=>p.id===r.id).t.ru);if(r.p!=null)A.equal(nick(D,r.p),nick(DB,r.p))}
 A.deepEqual(upgrade(copy(SAVE),D,OLD),s)});
test('игрок или задание пропали из базы: дни целы, партия без задания сбрасывается',()=>{const s=upgrade(copy(SAVE),DB,OLD),p=s.days[1][0].p;let z=upgrade(copy(s),rebuild(p),OLD);A.deepEqual(z,s);
 z=upgrade(copy(s),rebuild(0,s.cur.ids[5]),OLD);A.equal(z.cur,null);A.deepEqual(z.days,s.days);z=upgrade(copy(s),rebuild(0,s.cur.ids[0]),OLD);A.ok(z.cur)});
test('мусор вместо сохранения не ломает игру',()=>{for(const x of[null,1,'x',[],{},{days:1}])A.equal(upgrade(x,DB,OLD),null)});
test('id задания: порядок не важен, новое дописывается, правка текста через реестр',()=>{const out=execFileSync('python3',['-c',`
import json,sys; sys.path.insert(0,"data"); from ids import assign
r=json.load(open("data/prompt_ids.json")); t=list(r.values()); a=dict(zip(t,assign(t,r)))
u=["Совсем новое"]+t[::-1]; n=len(r); b=dict(zip(u,assign(u,r))); assert all(a[x]==b[x] for x in t) and len(r)==n+1
r[a[t[0]]]="Другая формулировка"; c=assign(["Другая формулировка"]+t[1:]+["Совсем новое"],r); assert c[0]==a[t[0]] and len(r)==n+1
print("ok")`],{cwd:__dirname+'/..'})+'';A.equal(out.trim(),'ok')});
