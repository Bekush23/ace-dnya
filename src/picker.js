/* Поле ника со списком подсказок: «Кто в дыму?» и «Трансферы». f, q, l: форма, поле и список; used() -> места уже названных;
   guess(i): выбран игрок; note(ключ, подстановки, ошибка): строка под полем */
function picker({f,q,l,used,guess,note}){let pick=[],at=-1;const F=$(f),Q=$(q),L=$(l);
 const hint=i=>{const x=SB.facts(i);return[x.land==null?'':two(SB.lands[x.land]),x.team==null?'':SB.teams[x.team]].filter(Boolean).join(', ')};
 function list(a){pick=a;at=-1;L.textContent='';L.hidden=!a.length;Q.setAttribute('aria-expanded',!!a.length);Q.removeAttribute('aria-activedescendant');
  a.forEach((i,k)=>{const li=el('li');li.id=l+k;li.setAttribute('role','option');li.setAttribute('aria-selected',false);li.append(el('b','',DB.players[i].n),el('span','',hint(i)));li.onpointerdown=e=>e.preventDefault();li.onclick=()=>guess(i);L.append(li)})}
 const move=d=>{const n=pick.length;if(!n)return;at=(at+d+(at<0&&d<0?1:0)+n)%n;[...L.children].forEach((e,k)=>e.setAttribute('aria-selected',k===at));Q.setAttribute('aria-activedescendant',l+at)};
 const shake=(k,p)=>{note(k,p,true);F.classList.remove('shake');void F.offsetWidth;F.classList.add('shake')};
 Q.oninput=()=>{note('');list(suggest(Q.value,DB,used()))};
 Q.onkeydown=e=>{if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();if(L.hidden)Q.oninput();move(e.key==='ArrowDown'?1:-1)}else if(e.key==='Escape')list([])};
 Q.onfocus=()=>{fit();if(Q.value)Q.oninput()};Q.onblur=()=>{list([]);setTimeout(fit,0)};
 F.onsubmit=e=>{e.preventDefault();if(at>=0)return guess(pick[at]);const r=findPlayer(Q.value,DB);
  if(r.status==='empty')return Q.focus();if(r.status==='ok')return guess(r.i);if(r.status==='unknown')return shake('sm.unknown');
  const free=r.list.filter(i=>!used().includes(i)).slice(0,6);if(!free.length)return shake('sm.used',{nick:DB.players[r.list[0]].n});Q.focus();list(free);shake('sm.many')};
 return{list,shake}}
/* «Поделиться» текстом: на телефоне системное окно, иначе буфер обмена и поле box; btn: кнопка */
async function shareOut(t,box,btn){if(navigator.share&&matchMedia('(pointer:coarse)').matches)try{return await navigator.share({text:t})}catch(e){if(e.name==='AbortError')return}
 $(box).value=t;$(box).hidden=false;try{await navigator.clipboard.writeText(t);put(btn,'copied')}catch{$(box).focus();$(box).select();put(btn,'copy.hand')}}
