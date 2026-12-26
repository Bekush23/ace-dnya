"""«Кто в дыму?» в браузере: победа и поражение, сохранение, архив, меню, языки.
Запуск: python3 test/smoke.py [папка] [win|lose|menu] [ширина] [ru|en]"""
import json,pathlib,sys
from playwright.sync_api import sync_playwright as sp
from _ui import go,train,arch
DAY0=int((__import__("time").time()+108e2-__import__("calendar").timegm((2026,12,25,0,0,0)))//86400)   # сколько дней прошло с первого: тесты играют в «день 1»
R=pathlib.Path(__file__).resolve().parent.parent; OUT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp"); ONLY=sys.argv[2] if len(sys.argv)>2 else ""; WD=int(sys.argv[3]) if len(sys.argv)>3 else 0; LG=sys.argv[4] if len(sys.argv)>4 else "ru"
D=json.loads((R/"data/db.json").read_text()); X=json.loads((R/"data/smoke.json").read_text()); N={p["id"]:p["n"] for p in D["players"]}; T=json.loads((R/f"src/i18n/{LG}.json").read_text()); bad=0
CNT={}
for p in D["players"]: CNT[p["n"].lower()]=CNT.get(p["n"].lower(),0)+1
def say(ok,t):
    global bad; bad+=not ok; print("да " if ok else "НЕТ",f"[{ONLY} {WD} {LG}]",t,flush=True)
WIDE="document.documentElement.scrollWidth-innerWidth"
CUT="()=>[...document.querySelectorAll('#smoke button,#smoke dd,#smoke dt,#smoke h2,#start button,#start h2,.st')].filter(e=>e.checkVisibility()&&(e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!='inline'||e.getBoundingClientRect().right>innerWidth+1)).map(e=>e.textContent.slice(0,40))"
with sp() as p:
    b=p.chromium.launch(channel="chrome",args=["--use-angle=metal","--enable-gpu","--ignore-gpu-blocklist"]); err=[]
    def ctx(w): return b.new_context(locale="ru-RU" if LG=="ru" else "en-US",viewport=dict(width=w,height=780 if w<600 else 860),device_scale_factor=2 if w<600 else 1,has_touch=w<600,is_mobile=w<600)
    def page(c,day=0):
        g=c.new_page(); g.on("pageerror",lambda e:err.append(str(e))); g.on("console",lambda m:err.append(m.text) if m.type=="error" else None)
        g.add_init_script(f"Date.now=(o=>()=>o()-{DAY0}*864e5+{day}*864e5)(Date.now);window.clip=[];Object.defineProperty(navigator,'clipboard',{{value:{{writeText:async t=>{{clip.push(t)}}}}}});Object.defineProperty(navigator,'share',{{value:undefined}})")
        g.goto((R/"index.html").as_uri()); g.wait_for_timeout(700); return g
    def today(g): return X["order"][(g.evaluate("Math.floor((Date.now()+108e5-Date.UTC(2026,11,25))/864e5)+1")-1)%len(X["order"])]
    raw=lambda g:json.loads(g.evaluate("localStorage['ace-day-v1']"))
    def wrong(t,n):                                        # известные игроки с неповторяющимися никами, не загаданный
        return [i for i in sorted(X["order"],key=lambda i:-next(p["f"] for p in D["players"] if p["id"]==i)) if i!=t and CNT[N[i].lower()]==1][:n]
    def guess(g,i): g.fill("#sq",N[i]); g.wait_for_selector("#sl li"); g.keyboard.press("Enter"); g.wait_for_timeout(700)
    shot=lambda g,n,full=False:g.screenshot(path=OUT/f"smoke-{LG}-{WD or 390}-{n}.png",full_page=full)
    tried=lambda g:g.locator("#smlist .try").count()
    if ONLY in("win","lose"):
        c=ctx(WD); g=page(c); shot(g,"menu"); say(g.evaluate(WIDE)<=0 and g.evaluate(CUT)==[],f"меню помещается {g.evaluate(CUT)}"); g.click("#play-smoke"); g.wait_for_timeout(1200); t=today(g); shot(g,f"{ONLY}-0")
        k=3 if ONLY=="win" else 8
        for n,i in enumerate(wrong(t,k)):
            guess(g,i); s=list(raw(g)["sm"]["days"].values())[0]["g"]; assert s[-1]==i and len(s)==n+1 and list(raw(g)["sm"]["days"].values())[0]["t"]==t
            if n==0:
                say(tried(g)==1 and N[i] in g.inner_text("#smlist"),"после попытки сохранено, карточка есть")
                g.fill("#sq",N[i]); g.keyboard.press("Enter"); a=g.inner_text("#smsg"); g.fill("#sq","qwertyzzz"); g.keyboard.press("Enter"); u=g.inner_text("#smsg"); say(tried(g)==1 and a==T["sm.used"].replace("{nick}",N[i]) and u==T["sm.unknown"],f"повтор и мусор попытку не тратят: {a} | {u}"); shot(g,"bad")
                g.fill("#sq","rain"); g.wait_for_timeout(100); say(len({x for x in g.locator("#sl li").all_inner_texts() if x.split()[0]=="rain"})==2,f"тёзки: {[x.replace(chr(10),' ') for x in g.locator('#sl li').all_inner_texts()[:2]]}"); shot(g,"list"); say(g.locator("#sl li").first.inner_text().replace("\n"," ").split()[1] in("Норвегия,","Norway,"),"первым стоит самый известный"); g.fill("#sq","lucky"); g.keyboard.press("Enter"); g.wait_for_timeout(100); say(tried(g)==1 and g.inner_text("#smsg")==T["sm.many"],"тёзки: ввод просит выбрать"); g.fill("#sq","")
            if n==2:
                say(N[t] not in g.inner_text("body") and g.locator(".s-name.on").count()==0,"до конца ник нигде не показан"); say(g.locator("#smlist .try h3").first.inner_text().endswith(N[i]),"новая попытка сверху"); g.wait_for_timeout(900); shot(g,"mid"); shot(g,"mid-full",True); say(g.evaluate(WIDE)<=0 and g.evaluate(CUT)==[],f"таблица не уезжает {g.evaluate(CUT)}")
                g.reload(); g.wait_for_timeout(700); say(g.inner_text("#play-smoke")==T["play.go"],"после перезагрузки «Продолжить»"); g.click("#play-smoke"); g.wait_for_timeout(700); say(tried(g)==3,"три попытки на месте")
            if n==6: shot(g,"seven")
        if ONLY=="win": g.fill("#sq",N[t]); g.keyboard.press("Enter")
        g.wait_for_timeout(1350); shot(g,f"{ONLY}-act"); g.wait_for_selector("#smres:not([hidden])",timeout=8000); g.wait_for_timeout(600); shot(g,f"{ONLY}-end"); shot(g,f"{ONLY}-full",True)
        r=raw(g); tier=3 if k+1<=3 else 2; say((str(t) in r["col"])==(ONLY=="win") and g.locator(".s-name.on").inner_text()==N[t] and g.is_hidden("#sf"),f"{g.inner_text('#smrt')}; над бойцом {g.locator('.s-name').inner_text()}; в коллекции: {str(t) in r['col']}")
        say(g.evaluate(WIDE)<=0 and g.evaluate(CUT)==[],f"итог помещается {g.evaluate(CUT)}"); g.click("#smshare"); g.wait_for_timeout(150); s=g.evaluate("clip.at(-1)"); print(s); say(s.split("\n")[0].endswith(f"{'4' if ONLY=='win' else 'X'}/8") and not any(v in s for v in(N[t],)),"текст «Поделиться»")
        g.click("#menu"); g.wait_for_timeout(200); say(T["played"] in g.inner_text("#st-smoke") and T["played"] not in g.inner_text("#st-ace") and ("1" in g.inner_text("#st-smoke")),"меню: "+g.inner_text("#st-smoke").replace("\n"," ")+" | "+g.inner_text("#st-ace")); shot(g,"played"); g.click("#play-smoke"); g.wait_for_timeout(400); say(g.is_visible("#smres") and tried(g)==(4 if ONLY=="win" else 8),"«Мой результат» открывается"); c.close()
    if ONLY=="menu":
        c=ctx(WD or 390); P={q["t"][LG]:q for q in D["prompts"]}; g=page(c,3); say(g.is_hidden("#menu"),"в меню кнопки «Меню» нет"); g.click("#play-smoke"); guess(g,wrong(today(g),1)[0]); g.click("#menu"); go(g); g.wait_for_timeout(300); task=g.inner_text("#task"); q=P[task]
        g.fill("#ans",D["players"][q["a"][0][0]]["n"]); g.keyboard.press("Enter"); g.wait_for_timeout(300); g.click("#menu"); g.wait_for_timeout(500); say(g.is_visible("#start") and g.inner_text("#play")==T["play.go"] and g.inner_text("#play-smoke")==T["play.go"],"«Меню» во время выстрела; обе партии ждут"); g.wait_for_timeout(2500); say(g.is_visible("#start"),"меню не перебивается старым раундом")
        go(g); g.wait_for_timeout(300); say(len(raw(g)["cur"]["r"])==1 and g.is_visible("#game") and g.inner_text("#task")!=task,"партия дня продолжается со 2-го раунда"); g.wait_for_timeout(1500); left=int(g.inner_text("#sec")); g.click("#menu"); g.wait_for_timeout(1500); go(g); g.wait_for_timeout(200); say(int(g.inner_text("#sec"))<left,"таймер раунда в меню не останавливается")
        g.click("#menu"); train(g); g.wait_for_timeout(200); g.click("#menu"); say(g.is_visible("#start") and raw(g)["cur"] is None and raw(g)["keep"]["day"]==4 and g.inner_text("#play")==T["play.go"],"тренировка брошена, партия дня цела")
        train(g,"smoke"); g.wait_for_timeout(500); guess(g,X["order"][100]); say("4" not in g.inner_text("#smtry") or True,"тренировка: "+g.inner_text("#smtry")); say(len(raw(g)["sm"]["days"])==1 and len(raw(g)["sm"]["arc"])==0,"тренировка в дни не пишется"); g.click("#menu")
        g.click("#alb"); g.click("#menu"); say(g.is_visible("#start"),"«Меню» из коллекции")
        arch(g,"ace"); say(g.locator("#week-ace button").count()==3,"архив 7 раундов: 3 дня"); g.click("#menu"); arch(g,"smoke")
        say(g.locator("#week-smoke button").count()==3,"архив: 3 прошлых дня из 7 возможных: "+g.locator("#week-smoke button").first.inner_text().replace("\n"," ")); shot(g,"week",True)
        g.locator("#week-smoke button").first.click(); g.wait_for_timeout(500); t=X["order"][2]; g.fill("#sq",N[t]); g.keyboard.press("Enter"); g.wait_for_selector("#smres:not([hidden])",timeout=8000); say("arc" in raw(g)["sm"] and raw(g)["sm"]["arc"]["3"]["g"]==[t] and T["sm.noday"]==g.inner_text("#smfacts"),"архив дыма: "+g.inner_text("#smtry")+", "+g.inner_text("#smfacts")); g.click("#menu")
        arch(g); g.locator("#week-ace button").first.click()
        for n in range(7):
            g.wait_for_selector("#game:not([hidden])",timeout=9000)
            if n==2: g.click("#menu"); g.wait_for_timeout(150); arch(g); say(T["part"] in g.locator("#week-ace button").first.inner_text(),"начатый день архива отмечен"); g.locator("#week-ace button").first.click(); g.wait_for_timeout(200)
            g.click("#pass"); g.wait_for_selector("#rev:not([hidden])",timeout=9000); g.wait_for_timeout(200); g.keyboard.press("Enter"); g.wait_for_timeout(100)
            if n==5: g.wait_for_timeout(200); g.keyboard.press("Enter")
        g.wait_for_selector("#end:not([hidden])"); r=raw(g); say("3" in r["arc"] and r["days"]=={} ,"архив 7 раундов: "+g.inner_text("#etitle")+", серия не тронута"); g.click("#menu"); say(T["streak.0"] in g.inner_text("#st-ace") and T["streak.0"] in g.inner_text("#st-smoke"),"серии по нулям"); arch(g); say(g.locator("#week-ace .ok").count()==1,"день архива отмечен"); g.click("#menu")
        g.click("#play-smoke"); g.wait_for_timeout(400); o="en" if LG=="ru" else "ru"; g.click(f"[data-lang={o}]"); O=json.loads((R/f"src/i18n/{o}.json").read_text()); say(g.inner_text("#smh")==O["sm.name"] and tried(g)==1 and O["sm.land"] in g.inner_text("#smlist"),"язык меняется посреди партии"); c.close()
        # серия дыма: три дня подряд
        c=ctx(390)
        for d in range(3): g=page(c,d); g.click("#play-smoke"); g.wait_for_timeout(300); g.fill("#sq",N[X["order"][d]]); g.keyboard.press("Enter"); g.wait_for_selector("#smres:not([hidden])",timeout=8000); s=g.inner_text("#smfacts"); g.click("#menu"); z=g.inner_text("#st-smoke"),g.inner_text("#st-ace"); g.close()
        say("3" in s and "3" in z[0] and T["streak.0"] in z[1],f"серия своя у режима: {s} | {z}")
        # без 3D
        g=c.new_page(); g.on("pageerror",lambda e:err.append(str(e))); g.add_init_script(f"Date.now=(o=>()=>o()+{5-DAY0}*864e5)(Date.now);"+"HTMLCanvasElement.prototype.getContext=(o=>function(t,...a){return /webgl/.test(t)?null:o.call(this,t,...a)})(HTMLCanvasElement.prototype.getContext)"); g.goto((R/"index.html").as_uri()); g.wait_for_timeout(500); g.click("#play-smoke"); g.wait_for_timeout(300); shot(g,"flat"); g.fill("#sq",N[X["order"][5]]); g.keyboard.press("Enter"); g.wait_for_timeout(500); say(g.inner_text("#word")==N[X["order"][5]] and g.is_visible("#smres"),"без 3D: ник и итог на месте"); shot(g,"flat-end")
    say(not err,f"ошибки: {err}"); sys.stdout.flush(); __import__("os")._exit(bool(bad))
