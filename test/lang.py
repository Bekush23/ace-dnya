"""Два языка в браузере: выбор при первом входе, адреса / и /en/, переключатель, вызов и код между языками, длинные строки на 360.
Запуск: python3 test/lang.py [папка] [address|switch|duel|width|game]"""
import json,pathlib,re,sys
from playwright.sync_api import sync_playwright as sp
R=pathlib.Path(__file__).resolve().parent.parent; OUT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp"); ONLY=sys.argv[2] if len(sys.argv)>2 else ""; bad=0
D=json.loads((R/"data/db.json").read_text()); BY={t:q for q in D["prompts"] for t in q["t"].values()}; PG={"":(R/"index.html").read_text(),"en/":(R/"en/index.html").read_text()}
SITE=re.search(r'hreflang="ru" href="([^"]+)"',PG[""])[1]
NOGL="HTMLCanvasElement.prototype.getContext=(o=>function(t,...a){return /webgl/.test(t)?null:o.call(this,t,...a)})(HTMLCanvasElement.prototype.getContext);"
CLIP="window.clip=[];Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{clip.push(t)}}});Object.defineProperty(navigator,'share',{value:undefined});"
def say(ok,t):
    global bad; bad+=not ok; print("да " if ok else "НЕТ",t,flush=True)
CYR="""()=>{const o=[],c=/[А-Яа-яЁё]/;for(const e of document.querySelectorAll('title,body *')){if(/^(SCRIPT|STYLE)$/.test(e.tagName)||e.closest('[hidden],#rounds,#score,#ammo')&&!e.checkVisibility())continue;for(const n of e.childNodes)if(n.nodeType===3&&c.test(n.data))o.push(n.data);for(const a of['aria-label','placeholder','title','alt'])if(c.test(e.getAttribute(a)||''))o.push(a+': '+e.getAttribute(a))}return o}"""
# кнопки: текст целиком внутри, в экран помещаются; страница не шире экрана
FIT="""()=>{const o=[];for(const e of document.querySelectorAll('button,.price li,summary,#sec,#score,#duel th,#board .head,label')){if(!e.checkVisibility({visibilityProperty:true}))continue;const r=e.getBoundingClientRect(),q=document.createRange();q.selectNodeContents(e);const t=q.getBoundingClientRect();
 if(r.left<-1||r.right>innerWidth+1||e.scrollWidth>e.clientWidth+1||t.left<r.left-1||t.right>r.right+1||t.top<r.top-1||t.bottom>r.bottom+1)o.push((e.id||e.className||e.tagName)+': '+e.textContent.slice(0,40))}
 if(document.documentElement.scrollWidth>innerWidth)o.push('страница шире экрана');return o}"""
with sp() as p:
    b=p.chromium.launch(channel="chrome",args=["--use-angle=metal","--enable-gpu","--ignore-gpu-blocklist"]); err=[]
    def ctx(loc,w=390,h=780):
        c=b.new_context(locale=loc,viewport=dict(width=w,height=h),device_scale_factor=2 if w<600 else 1,has_touch=w<600,is_mobile=w<600)
        def serve(r):
            u=r.request.url.split("#")[0].split("?")[0]; k=u[len(SITE):].replace("index.html","") if u.startswith(SITE) else None
            r.fulfill(body=PG[k],content_type="text/html; charset=utf-8") if k in PG else r.abort()
        c.route("**/*",serve); return c
    def page(c,path="",gl=False,day=0):
        g=c.new_page(); g.on("pageerror",lambda e:err.append(str(e))); g.add_init_script(("" if gl else NOGL)+CLIP+f"Date.now=(o=>()=>o()+{day}*864e5)(Date.now)"); g.goto(path if path.startswith("http") else SITE+path); g.wait_for_timeout(900 if gl else 200); return g
    lang=lambda g:(g.evaluate("document.documentElement.lang"),g.url.split("#")[0][len(SITE):],g.inner_text("#start h1") if g.is_visible("#start") else "")
    nicks={i:x["n"] for i,x in enumerate(D["players"])}
    def play(g,ks,l,each=None,typed=None):
        used=[]; tasks=[]
        if g.is_visible("#play"): g.click("#play")
        for n,k in enumerate(ks):
            g.wait_for_selector("#game:not([hidden])",timeout=9000); t=g.inner_text("#task"); q=BY[t]; tasks.append(q["id"]); assert t==q["t"][l],t
            each and each(n,"round")
            if k:
                i=next(i for i,z in q["a"] if z==k and nicks[i] not in used); used.append(nicks[i]); g.fill("#ans",nicks[i]); g.keyboard.press("Enter")
            else: g.click("#pass")
            each and each(n,"shot"); g.wait_for_selector("#rev:not([hidden])",timeout=9000); g.wait_for_timeout(200); each and each(n,"res"); g.keyboard.press("Enter")
            if n==5: g.wait_for_timeout(200); g.keyboard.press("Enter")
        g.wait_for_selector("#end:not([hidden])"); g.wait_for_timeout(100); return tasks
    if ONLY in "address":
        for loc,path,want in [("ru-RU","",("ru","","Эйс дня")),("uk-UA","",("ru","","Эйс дня")),("be-BY","",("ru","","Эйс дня")),("kk-KZ","",("ru","","Эйс дня")),("en-US","",("en","en/","Ace of the Day")),("de-DE","",("en","en/","Ace of the Day")),("ru-RU","en/",("en","en/","Ace of the Day")),("en-US","en/",("en","en/","Ace of the Day"))]:
            c=ctx(loc); g=page(c,path); say(lang(g)==want,f"браузер {loc}, адрес /{path}: {lang(g)}"); c.close()
        c=ctx("ru-RU"); g=page(c); g.click("[data-lang=en]"); say(lang(g)==("en","en/","Ace of the Day") and g.title()=="Ace of the Day","RU -> EN без перезагрузки, адрес /en/"); g.reload(); g.wait_for_timeout(200); say(lang(g)[0]=="en","после перезагрузки остаётся английский")
        g=page(c); say(lang(g)[:2]==("en","en/"),"выбор помнится и на главном адресе"); g.click("[data-lang=ru]"); say(lang(g)==("ru","","Эйс дня"),"обратно на русский, адрес главный"); c.close()
        for path,l in (("","ru"),("en/","en")):
            m=lambda k:re.search(k,PG[path])[1]; T=json.loads((R/f"src/i18n/{l}.json").read_text()); say(m(r"<title[^>]*>([^<]+)")==T["title"] and m(r'og:description" content="([^"]+)')==T["meta.desc"] and m(r'og:image" content="([^"]+)')==SITE+path+"og.jpg" and m(r'canonical" href="([^"]+)')==SITE+path and len(re.findall('rel="alternate" hreflang',PG[path]))==3 and (R/path/"og.jpg").exists(),f"/{path}: title, описание, картинка, canonical, hreflang")
            js=b.new_context(java_script_enabled=False); g=js.new_page(); g.set_content(PG[path]); say(g.inner_text("#play")==T["play"],f"/{path}: текст виден без скриптов: {g.inner_text('#play')}"); js.close()
    if ONLY in "switch":
        raw=lambda g:g.evaluate("localStorage['ace-day-v1']"); c=ctx("ru-RU"); g=page(c); play(g,[3,2,1,0,3,2,1],"ru")
        s=raw(g); ru=g.inner_text("#facts"); g.click("[data-lang=en]"); say(raw(g)==s,"итог: переключение не меняет сохранение (партия, серия, коллекция)"); say(g.evaluate(CYR)==[],"итог: русского текста не осталось "+str(g.evaluate(CYR)[:3])); print("   ",ru,"|",g.inner_text("#facts"))
        say(bool(re.search(r"Streak: 1 day\. New tasks in \d+h \d+m\.",g.inner_text("#facts"))),"таймер в часах и минутах")
        g.locator("#list .line").nth(1).click(); g.click("#copy"); g.click("[data-lang=ru]"); say(g.locator("#list .line").nth(1).get_attribute("aria-expanded")=="true" and "Эйс дня №" in g.input_value("#copybox"),"раскрытый раунд остаётся раскрытым, текст в поле переведён"); g.click("[data-lang=en]")
        g.click("#pic"); g.wait_for_selector("#card:not([hidden])"); a=g.get_attribute("#cimg","src"); g.click("[data-lang=ru]"); g.wait_for_function("a=>document.getElementById('cimg').src!==a",arg=a); say(True,"картинка перерисована на новом языке")
        # раунд идёт, поверх открылся вызов: переключение не трогает таймер
        g.click("#vs"); g.fill("#nmi","Саша"); g.keyboard.press("Enter"); g.wait_for_timeout(200); link=g.evaluate("clip.at(-1)").split("\n")[-1]; c2=ctx("ru-RU"); g=page(c2); g.click("#train"); g.wait_for_timeout(1200); t0=g.evaluate("JSON.parse(localStorage['ace-day-v1']).cur.t0"); g.evaluate("h=>location.hash=h",link.split("#")[1]); g.wait_for_selector("#inv:not([hidden])"); s=raw(g); g.click("[data-lang=en]"); g.wait_for_timeout(700)
        say(raw(g)==s and "scored" in g.inner_text("#iname"),"вызов поверх партии: "+g.inner_text("#iname")); g.click("#later"); g.wait_for_timeout(200); left=int(g.inner_text("#sec")); true=g.evaluate("t=>Math.ceil((t+25e3-Date.now())/1e3)",t0); say(abs(left-true)<=1 and g.inner_text("#task") in {q["t"]["en"] for q in D["prompts"]},f"партия идёт дальше на английском, на таймере {left}, должно быть {true}"); c.close(); c2.close()
    if ONLY in "duel":
        a=ctx("ru-RU"); g=page(a); ids=play(g,[3,2,1,0,3,1,2],"ru"); g.click("#vs"); g.fill("#nmi","Саша"); g.keyboard.press("Enter"); g.wait_for_timeout(200); t=g.evaluate("clip.at(-1)"); print("   ",t.replace("\n"," / "))
        e=ctx("en-US"); f=page(e,t.split("\n")[-1]); say(lang(f)[:2]==("en","en/") and f.inner_text("#iname")=="Саша scored 170. Beat that?","друг с английским браузером: "+f.inner_text("#iname")); f.screenshot(path=OUT/"en-inv.png"); f.click("#accept"); got=play(f,[2,2,2,0,1,1,3],"en"); say(got==ids,"у друга те же 7 заданий на английском")
        x=[z for z in f.evaluate(CYR) if z!="Саша" and "Саша" not in z]; say(f.is_visible("#duel") and x==[],"сравнение: "+f.inner_text("#duel h2")+str(x)); f.screenshot(path=OUT/"en-duel.png")
        f.click("#vs"); f.fill("#nmi","Alex"); f.keyboard.press("Enter"); f.wait_for_timeout(200); t=f.evaluate("clip.at(-1)"); print("   ",t.replace("\n"," / ")); say(bool(re.match(r"I scored \d+/400 on Ace of the Day\. Beat that\?\n",t)) and "/en/#v1." in t,"ответный вызов на английском, ссылка на /en/")
        h=page(a,t.split("\n")[-1]); say(lang(h)[:2]==("ru","") and "Alex" in h.inner_text("#duel"),"русский друг открыл ссылку /en/ на русском: "+h.inner_text("#duel h2"))
        # код переноса
        g.click("#alb2"); code=g.input_value("#mvout"); n=ctx("en-US"); m=page(n); m.click("#alb"); m.click("#move summary"); m.fill("#mvin",code); m.click("#mvadd"); say(m.inner_text("#mvmsg")=="Added: 6 players, 1 day.","код с русской версии: "+m.inner_text("#mvmsg")); say(m.evaluate("JSON.stringify(Object.keys(JSON.parse(localStorage['ace-day-v1']).col).sort())")==g.evaluate("JSON.stringify(Object.keys(JSON.parse(localStorage['ace-day-v1']).col).sort())"),"коллекция та же")
        m.click("[data-k=lands]"); m.locator("#groups .g").first.click(); say(m.evaluate(CYR)==[],"коллекция на английском: "+m.locator("#groups .g b").first.inner_text())
        # ник кириллицей
        m.click("#back"); m.click("#train"); m.wait_for_timeout(200); q=BY[m.inner_text("#task")]; say(True,"задание: "+q["t"]["en"]); A={"симпл":"s1mple","зайву":"ZywOo","нико":"NiKo","девайс":"device","каррыган":"karrigan","каррриган":"karrigan","донк":"donk","монеси":"m0NESY","фаллен":"FalleN","паша":"pashaBiceps","снакс":"Snax","джейм":"Jame","рейн":"rain","твистз":"Twistzz","шокс":"shox","флаша":"flusha","эйпекс":"apEX","форест":"f0rest"}
        hit=next(((k,v) for k,v in A.items() if any(nicks[i]==v for i,_ in q["a"])),None)
        if hit: m.fill("#ans",hit[0]); m.keyboard.press("Enter"); m.wait_for_selector("#rev:not([hidden])",timeout=9000); say(m.inner_text("#rt")==hit[1],f"в английской версии {hit[0]} -> {m.inner_text('#rt')}")
        else: print("    (на это задание нет ника из списка, проверено в i18n.test.js)")
    if ONLY in "width":
        for l,loc in (("ru","ru-RU"),("en","en-US")):
            c=ctx(loc,360,740); g=page(c,gl=True); res=[]; chk=lambda n:res.extend(f"{n}: {x}" for x in g.evaluate(FIT)); chk("старт")
            def each(n,w):
                if w=="round":
                    chk("раунд"); 
                    if n==1: g.fill("#ans","qwertyzz"); g.keyboard.press("Enter"); g.wait_for_timeout(120); chk("ошибка")
                    if n==2: g.click("#dbl"); chk("удвоен")
                    if n==3: chk("потрачено")
                if w=="res": chk("результат")
            play(g,[3,2,1,0,3,2,1],l,each); chk("итог"); [x.click() for x in g.locator("#list button.quiet:visible").all()]; chk("все ответы"); g.click("#copy"); chk("копия"); g.click("#pic"); g.wait_for_selector("#card:not([hidden])"); chk("картинка"); g.click("#vs"); chk("имя"); g.fill("#nmi","Ы"*16); g.keyboard.press("Enter"); g.wait_for_timeout(200); chk("вызов отправлен"); link=g.evaluate("clip.at(-1)").split("\n")[-1]
            g.click("#alb2"); chk("коллекция"); [ (g.click(f"[data-k={k}]"),chk(k)) for k in("lands","majors")]; g.click("#move summary"); chk("перенос"); g.reload(); g.wait_for_timeout(300); chk("старт после партии")
            c2=ctx(loc,360,740); g=page(c2,link); chk("приглашение"); g.click("#later"); g=page(c2,SITE+"#v1.bad"); chk("битая ссылка")
            g.evaluate("localStorage['ace-day-v1']=JSON.stringify({...JSON.parse(localStorage['ace-day-v1']),days:Object.fromEntries(Array.from({length:120},(_,i)=>[i+1,Array(7).fill({tier:1,dbl:false,old:true})]))})"); g=page(c2,day=120); chk("серия 120"); print("   ",g.inner_text("#play")); g.click("#train"); play(g,[0]*7,l); chk("сравнение"); say(res==[],f"{l}, ширина 360, всё помещается {res[:6]}"); c.close(); c2.close()
    if ONLY in "game":
        c=ctx("en-US"); g=page(c,gl=True); shot=lambda n:g.screenshot(path=OUT/f"en-{n}.png"); cy=[]; shot("start"); cy+=g.evaluate(CYR); feed=[]
        def each(n,w):
            cy.extend(g.evaluate(CYR))
            if n==0 and w=="round": g.wait_for_timeout(700); shot("round")
            if n==1 and w=="shot": g.wait_for_timeout(1150); shot("head"); feed.extend(g.locator(".s-kill").all_inner_texts())
            if n==2 and w=="shot": g.wait_for_timeout(2600); shot("ace"); feed.extend(g.locator(".s-kill").all_inner_texts()); cy.extend(g.evaluate(CYR))
            if n==1 and w=="res": shot("res")
            if n==3 and w=="round": g.fill("#ans","qwertyzz"); g.keyboard.press("Enter"); g.wait_for_timeout(500); cy.extend(g.evaluate(CYR)); shot("err")
        play(g,[1,2,3,0,2,1,3],"en",each); print("    лента:",[x.replace("\n"," ") for x in feed]); g.wait_for_timeout(500); shot("end"); g.screenshot(path=OUT/"en-end-full.png",full_page=True); print("    итог:",g.inner_text("#etitle"),g.inner_text("#total"),"|",g.inner_text("#rank"),"|",g.inner_text("#gtext"),"|",g.inner_text("#facts"))
        g.click("#pic"); g.wait_for_selector("#card:not([hidden])"); g.wait_for_timeout(300); g.locator("#cimg").screenshot(path=OUT/"en-pic.png"); g.click("#copy"); print("    копия:",g.input_value("#copybox").replace("\n"," / ")); cy+=g.evaluate(CYR); g.click("#alb2"); g.click("[data-k=lands]"); g.locator("#groups .g").first.click(); g.wait_for_timeout(200); shot("col"); cy+=g.evaluate(CYR); say(cy==[],"за всю партию ни одной русской буквы "+str(cy[:4])); c.close()
    say(not err,f"ошибки: {err}"); sys.stdout.flush(); __import__('os')._exit(bool(bad))  # b.close() иногда зависает
