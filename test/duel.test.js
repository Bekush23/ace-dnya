const test=require('node:test'),A=require('node:assert/strict');
const D=require('../src/duel.js'),DB=require('../data/db.json'),C=require('../src/core.js');
const mk=(d,ts,dbl)=>C.dailySet(d,DB.prompts,DB.past).map((id,i)=>({id,tier:ts[i],dbl:i===dbl,p:DB.players[i].id})),r=mk(1,[3,2,1,0,3,1,2],4),open=h=>D.unpackDuel(h,DB.prompts);
test('ссылка собирается и разбирается без потерь',()=>{for(const [day,x,name] of[[1,r,'Саша'],[0,mk(9,[0,0,0,0,0,0,0],-1),''],[99999,mk(3,[3,3,3,3,3,3,3],0),'😀'.repeat(16)],[2,mk(2,[0,1,2,3,0,1,2],3),'Zoë-_+/ "&?#%'],[5,mk(5,[3,1,1,1,1,1,1],-1),'Ы'.repeat(16)]]){const l=D.packDuel({day,r:x,name}),v=open('#'+l);
 A.match(l,/^[\w.-]+$/);A.equal(v.day,day);A.equal(v.name,name);A.equal(v.gone,false);A.deepEqual(v.ids,x.map(y=>y.id));A.deepEqual(v.r,x.map(({id,tier,dbl})=>({id,tier,dbl})));A.equal(v.score,x.reduce((a,y)=>a+C.score(y.tier,y.dbl),0))}});
test('в ссылке нет ни ников, ни номеров игроков',()=>{const l=D.packDuel({day:1,r,name:'Саша'}),z=D.packDuel({day:1,r:r.map(({id,tier,dbl})=>({id,tier,dbl})),name:'Саша'});A.equal(l,z)});
test('битая ссылка: любой испорченный знак, обрезка, мусор',()=>{const l=D.packDuel({day:1,r,name:'Саша'});for(let i=0;i<l.length;i++){A.equal(open(l.slice(0,i)),null);A.equal(open(l.slice(0,i)+(l[i]==='a'?'b':'a')+l.slice(i+1)),null,i+'');A.equal(open(l.slice(0,i)+l.slice(i+1)),null)}
 for(const x of['','#','v1','v2.1.x','%','#<script>','a'.repeat(1e5),null,undefined])A.equal(open(x),null)});
const sign=s=>{let h=2166136261;for(const c of s)h=Math.imul(h^c.charCodeAt(0),16777619);return s+'.'+(h>>>0).toString(36)};
test('подделка с верной суммой: неверный счёт, два удвоения, повтор задания',()=>{const p=D.packDuel({day:1,r,name:''}).split('.').slice(0,6),f=(i,v)=>open(sign(p.map((x,k)=>k===i?v:x).join('.')));A.ok(f(1,'1'));A.equal(f(4,'400'),null);A.equal(f(3,'7721312'),null);A.equal(f(2,p[2].slice(0,5).repeat(7)),null);A.equal(f(5,'____'),null);A.equal(f(2,'zzzzz'+p[2].slice(5)).gone,true)});
test('имя: до 16 символов, без управляющих знаков; код остаётся текстом',()=>{A.equal(D.cleanName('  a \n\u202e b\u0000 '),'a b');A.equal([...D.cleanName('я'.repeat(50))].length,16);A.equal(open(D.packDuel({day:1,r,name:'<script>x</script>'})).name,'<script>x</scrip')});
test('текст вызова',()=>{A.equal(D.duelText(r,'http://x/#1'),'Я набрал 220 из 400 в "Эйсе дня". Побьёшь?\n🟨🟪🟦⬛🟨🟦🟪\nhttp://x/#1')});
