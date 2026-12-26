"""«Трансферы» в браузере: победа и поражение, сохранение, архив, меню, языки.
Запуск: python3 test/transfers.py [папка] [win|lose|menu|fit] [ширина] [ru|en]"""
import json,pathlib,re,sys,os
from playwright.sync_api import sync_playwright as sp
from _ui import go,train,arch
R=pathlib.Path(__file__).resolve().parent.parent; a=sys.argv; OUT=pathlib.Path(a[1] if len(a)>1 else "/tmp"); ONLY=a[2] if len(a)>2 else "win"; WD=int(a[3]) if len(a)>3 else 360; LG=a[4] if len(a)>4 else "ru"
J=lambda f:json.loads((R/f).read_text()); D=J("data/db.json"); X=J("data/transfers.json"); P=D["players"]; IX={p["id"]:i for i,p in enumerate(P)}; N={p["id"]:p["n"] for p in P}; T=J(f"src/i18n/{LG}.json"); bad=0; CNT={}
for p in P: CNT[p["n"].lower()]=CNT.get(p["n"].lower(),0)+1
def say(ok,t):
    global bad; bad+=not ok; print("да " if ok else "НЕТ",f"[{ONLY} {WD} {LG}]",t,flush=True)
size=lambda t:X["c"][X["order"].index(t)].count(";")+1
free=lambda t:X["free"][X["order"].index(t)]                  # сколько первых команд открыто бесплатно
def fits(t): f=X["fit"][X["order"].index(t)]; return {P[f[i]]["id"]:f[i+1] for i in range(0,len(f),2)}
def wrong(t,n): f=fits(t); return [i for i in sorted(X["order"],key=lambda i:-P[IX[i]]["f"]) if i!=t and i not in f and CNT[N[i].lower()]==1][:n]
CUT="()=>[...document.querySelectorAll('#trans :is(button,h2,b,small,li,p),#start button')].filter(e=>e.checkVisibility()&&!e.closest('.sr')&&(e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!='inline'&&!['LI'].includes(e.tagName)||e.getBoundingClientRect().right>innerWidth+1)).map(e=>e.tagName+e.textContent.slice(0,40))"
OVER="()=>{const r=[...document.querySelectorAll('#tfroute li div')].map(e=>[...e.children].filter(c=>!c.classList.contains('sr')).map(c=>c.getBoundingClientRect())).filter(a=>a.length).map(a=>({l:Math.min(...a.map(x=>x.left)),r:Math.max(...a.map(x=>x.right)),t:Math.min(...a.map(x=>x.top)),b:Math.max(...a.map(x=>x.bottom))}));let n=0;r.forEach((a,i)=>r.forEach((b,j)=>{if(i<j&&a.l<b.r-1&&b.l<a.r-1&&a.t<b.b-1&&b.t<a.b-1)n++}));const m=document.getElementById('tfmap').getBoundingClientRect();return[n,r.filter(a=>a.b>m.bottom+1||a.r>m.right+1).length]}"
WIDE="document.documentElement.scrollWidth-innerWidth"
with sp() as p:
    b=p.chromium.launch(channel="chrome",args=["--use-angle=metal","--enable-gpu","--ignore-gpu-blocklist"]); err=[]
    def ctx(w): return b.new_context(locale="ru-RU" if LG=="ru" else "en-US",viewport=dict(width=w,height=740 if w<600 else 860),device_scale_factor=2 if w<600 else 1,has_touch=w<600,is_mobile=w<600)
    def page(c,day=0,extra=""):
        g=c.new_page(); g.on("pageerror",lambda e:err.append(str(e))); g.on("console",lambda m:err.append(m.text) if m.type=="error" and not (extra and "WebGL" in m.text) else None)
        g.add_init_script(f"Date.now=(o=>()=>o()+{day}*864e5)(Date.now);window.clip=[];Object.defineProperty(navigator,'clipboard',{{value:{{writeText:async t=>{{clip.push(t)}}}}}});Object.defineProperty(navigator,'share',{{value:undefined}});"+extra)
        g.goto((R/"index.html").as_uri()); g.wait_for_timeout(700); return g
    raw=lambda g:json.loads(g.evaluate("localStorage['ace-day-v1']")); num=lambda g:g.evaluate("Math.floor((Date.now()+108e5-Date.UTC(2026,11,25))/864e5)+1"); today=lambda g:X["order"][(num(g)-1)%len(X["order"])]
    shot=lambda g,n,full=False:g.screenshot(path=OUT/f"tf-{LG}-{WD}-{n}.png",full_page=full); opened=lambda g:g.locator("#tfroute li.on:not(.end):not(.free)").count()
    def guess(g,i): g.fill("#tq",N[i]); g.keyboard.press("Enter"); g.wait_for_timeout(500)
    def pick(g,n): g.fill("#tq",n); g.locator("#tl li").filter(has=g.locator("b",has_text=re.compile("^"+re.escape(n)+"$"))).first.click()   # как человек: из списка, у ника бывают тёзки
    def day_with(n,k=1):                                      # день, когда у загаданного n команд
        return next(d for d in range(1,len(X["order"])+1) if size(X["order"][d-1])==n)
    hidden=lambda g,t:not re.search(r'(?<![\w-])'+re.escape(N[t].lower())+r'(?![\w-])',(g.evaluate("[...document.querySelectorAll('body *')].filter(e=>!['SCRIPT','STYLE'].includes(e.tagName)).map(e=>[...e.childNodes].filter(n=>n.nodeType==3).map(n=>n.data).join(' ')+' '+[...e.attributes].map(a=>a.value).join(' ')+' '+(e.value||'')).join('|')").lower()))
    if ONLY in("win","lose"):
        c=ctx(WD); g0=page(c); base=num(g0); g0.close(); n=6 if ONLY=="win" else 10; g=page(c,day_with(n)-base); t=today(g); assert size(t)==n; m=n-free(t)
        g.click("#play-trans"); g.wait_for_timeout(500); shot(g,f"{ONLY}-0"); say(opened(g)==1 and g.locator("#tfroute li").count()==n+1,f"открыта первая команда, всего {n}, бесплатных {free(t)}: "+g.inner_text("#tfroute li.on").replace("\n"," ")); say(hidden(g,t),"ника нет на странице")
        say(T["tf.worth"].replace("{n}","100")==g.inner_text("#tfpts"),g.inner_text("#tfpts")); say(g.evaluate(WIDE)<=0 and g.evaluate(CUT)==[] and g.evaluate("innerWidth")==WD,f"начало помещается {g.evaluate(CUT)}")
        W=wrong(t,14); guess(g,W[0]); say(opened(g)==2 and N[W[0]] in g.inner_text("#tfused"),"неверный ответ открыл вторую: "+g.inner_text("#tfmsg"))
        g.fill("#tq",N[W[0]]); g.keyboard.press("Enter"); g.fill("#tq","qwertyzzz"); g.keyboard.press("Enter"); say(opened(g)==2 and g.inner_text("#tfmsg")==T["sm.unknown"],"повтор и мусор команду не открывают")
        g.fill("#tq","rain"); g.wait_for_timeout(100); say(len({x for x in g.locator("#tl li").all_inner_texts() if x.split()[0]=="rain"})==2,"тёзки в списке"); shot(g,"list"); g.fill("#tq","")
        g.reload(); g.wait_for_timeout(600); g.click("#play-trans"); g.wait_for_timeout(300); say(opened(g)==2 and hidden(g,t),"после перезагрузки партия на месте")
        if ONLY=="win":
            g.fill("#tq",N[t]); g.keyboard.press("Enter"); g.wait_for_timeout(650); shot(g,"win-act"); g.wait_for_selector("#tfres:not([hidden])",timeout=5000); g.wait_for_timeout(900)
            say(N[t] in g.inner_text("#tfroute") and str(t) in raw(g)["col"] and opened(g)==m,f"{g.inner_text('#tfrt')} Ник в конце маршрута, в коллекции")
        else:
            for k in range(3,m+1):
                g.click("#tfnext"); g.wait_for_timeout(120)
            say(opened(g)==m and g.inner_text("#tfpts")==T["tf.worth"].replace("{n}","20"),"кнопка открыла все, "+g.inner_text("#tfpts")); shot(g,"all"); say(not g.inner_text("#tfclue"),"подсказок ещё нет")
            guess(g,W[1]); a1=g.inner_text("#tfclue"); guess(g,W[2]); a2=g.inner_text("#tfclue").replace("\n"," "); say(T["tf.land"] in a1 and T["tf.letter"] not in a1 and T["tf.letter"]+" "+N[t][0].upper() in a2 and T["tf.last"] in a2,f"подсказки по очереди: {a2}"); say(hidden(g,t),"ника нет до последней попытки"); shot(g,"last"); shot(g,"last-full",True)
            say(g.evaluate(WIDE)<=0 and g.evaluate(CUT)==[] and g.evaluate(OVER)==[0,0],f"10 команд помещаются {g.evaluate(CUT)} {g.evaluate(OVER)}, карта {g.evaluate('document.getElementById(`tfmap`).offsetHeight')} px"); g.fill("#tq",N[W[3]]); g.keyboard.press("Enter"); g.wait_for_selector("#tfres:not([hidden])",timeout=5000); g.wait_for_timeout(900); say(N[t] in g.inner_text("#tfrt") and str(t) not in raw(g)["col"],g.inner_text("#tfrt"))
        shot(g,f"{ONLY}-end"); shot(g,f"{ONLY}-full",True); say(g.evaluate(WIDE)<=0 and g.evaluate(CUT)==[] and g.evaluate(OVER)==[0,0],f"итог помещается {g.evaluate(CUT)} {g.evaluate(OVER)}")
        g.click("#tfshare"); g.wait_for_timeout(100); s=g.evaluate("clip.at(-1)"); say(N[t] not in s and str(m) in s,s); g.click("#menu"); say(T["played"] in g.inner_text("#st-trans") and T["played"] not in g.inner_text("#st-ace")+g.inner_text("#st-smoke"),"меню: "+g.inner_text("#st-trans").replace("\n"," ")); shot(g,"menu",True); g.click("#play-trans"); g.wait_for_timeout(300); say(g.is_visible("#tfres"),"результат открывается")
    if ONLY=="menu":
        c=ctx(WD); g0=page(c); base=num(g0); g0.close(); g=page(c,12-base); t=today(g); g.click("#play-trans"); guess(g,wrong(t,1)[0]); g.click("#menu"); say(g.inner_text("#play-trans")==T["play.go"],"«Меню» посреди партии, потом «Продолжить»")
        train(g,"trans"); g.wait_for_timeout(200); g.click("#tfnext"); g.wait_for_timeout(100); say(len(raw(g)["tf"]["days"])==1 and not raw(g)["tf"]["arc"],"тренировка никуда не пишется"); g.click("#menu")
        arch(g,"trans"); say(g.locator("#week-trans button").count()==7,"архив: 7 дней"); g.locator("#week-trans button").first.click(); g.wait_for_timeout(300); a1=X["order"][10]; g.fill("#tq",N[a1]); g.keyboard.press("Enter"); g.wait_for_timeout(100); g.click("#menu"); g.wait_for_timeout(1800); say(g.is_visible("#start") and not g.evaluate("document.querySelector('#gold').classList.contains('on')"),"«Меню» во время вспышки"); say(raw(g)["tf"]["arc"]["11"]["w"]==1 and "11" not in raw(g)["tf"]["days"] and T["streak.0"] in g.inner_text("#st-trans"),"архив на серию не влияет"); arch(g,"trans"); say(g.locator("#week-trans .ok").count()==1,"день архива отмечен"); g.click("#menu")
        g.click("#play-trans"); g.wait_for_timeout(200); o="en" if LG=="ru" else "ru"; O=J(f"src/i18n/{o}.json"); g.click(f"[data-lang={o}]"); say(g.inner_text("#tfh")==O["tf.name"] and opened(g)==2 and hidden(g,t),"язык меняется посреди партии"); g.click(f"[data-lang={LG}]"); g.click("#menu")
        g.click("#play-smoke"); g.wait_for_timeout(500); say(g.is_visible("#gl") and g.evaluate("document.getElementById('scene').offsetHeight")>150,"после карты двор в «Кто в дыму?» на месте"); g.fill("#sq","s1mple"); g.keyboard.press("Enter"); g.wait_for_timeout(400); g.click("#menu"); go(g); g.wait_for_timeout(300); say(g.is_visible("#task"),"«7 раундов» открывается"); g.click("#menu"); g.close(); c=ctx(WD)
        # подходит, но другой; одинаковая карьера
        d=next(d for d in range(20,len(X["order"])+1) if any(v>free(X["order"][d-1]) and v<size(X["order"][d-1]) and CNT[N[k].lower()]==1 for k,v in fits(X["order"][d-1]).items())); t=X["order"][d-1]; q=next(k for k,v in fits(t).items() if free(t)<v<size(t) and CNT[N[k].lower()]==1)
        g=page(c,d-base); g.click("#play-trans"); guess(g,q); say(T["tf.fits"] in g.inner_text("#tfused") and opened(g)==2,g.inner_text("#tfmsg")); shot(g,"fits"); g.close()
        d=next(d for d,t in enumerate(X["order"],1) if any(v==size(t) and CNT[N[k].lower()]==1 for k,v in fits(t).items())); t=X["order"][d-1]; q=next(k for k,v in fits(t).items() if v==size(t)); g=page(c,d-base); g.click("#play-trans"); g.fill("#tq",N[q]); g.locator("#tl li").filter(has_text=re.compile("^"+re.escape(N[q]))).first.click(); g.wait_for_selector("#tfres:not([hidden])"); say(T["tf.twin"] in g.inner_text("#tfcard") and N[q] in g.inner_text("#tfroute"),f"та же карьера засчитана: {N[q]} вместо {N[t]}"); g.close()
        c=ctx(WD)
        d3=next(d for d in range(base+1,len(X["order"])+1) if all(CNT[N[X['order'][d+j-1]].lower()]==1 for j in range(3)))-base
        for k in range(3): g=page(c,d3+k); g.click("#play-trans"); pick(g,N[today(g)]); g.wait_for_selector("#tfres:not([hidden])"); s=g.inner_text("#tffacts"); g.click("#menu"); z=g.inner_text("#st-trans"),g.inner_text("#st-smoke"); g.close()
        say("3" in s and "3" in z[0] and T["streak.0"] in z[1],"серия своя: "+s)
        c=ctx(WD); g=page(c,d3,"HTMLCanvasElement.prototype.getContext=(o=>function(t,...a){return /webgl/.test(t)?null:o.call(this,t,...a)})(HTMLCanvasElement.prototype.getContext)"); g.click("#play-trans"); pick(g,N[today(g)]); g.wait_for_selector("#tfres:not([hidden])"); say(True,"без 3D играется")
        g.set_viewport_size(dict(width=WD,height=400)); g.click("#menu"); train(g,"trans"); g.focus("#tq"); g.keyboard.type("nik"); g.wait_for_timeout(300); shot(g,"kb"); say(g.evaluate("document.getElementById('tl').getBoundingClientRect().bottom<=innerHeight"),"список помещается над клавиатурой")
    if ONLY=="fit":                                                    # все маршрутов целиком: ничего не обрезано и не наезжает
        c=ctx(WD); g0=page(c); base=num(g0); g0.close(); g=page(c); res=[]
        for t in X["order"]:
            st={"f":2,"days":{},"cur":None,"col":{},"dev":"aaaaaa","tf":{"days":{str(base):{"t":t,"n":size(t),**({"s":free(t)} if free(t) else {}),"g":[0]*(size(t)+2)}},"arc":{}}}
            g.evaluate("s=>localStorage['ace-day-v1']=s",json.dumps(st)); g.goto((R/"index.html").as_uri()); g.click("#play-trans"); o=g.evaluate(OVER); w=g.evaluate(CUT); 
            if o!=[0,0] or w or g.evaluate(WIDE)>0: res.append((N[t],o,w))
        say(not res,f"маршрутов проверено {len(X['order'])}, с ошибками {len(res)}: {res[:8]}")
    say(not err,f"ошибки: {err[:3]}"); sys.stdout.flush(); os._exit(bool(bad))
