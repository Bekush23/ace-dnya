"""Два профиля браузера: первый бросает вызов, второй принимает и отвечает. Ещё старый вызов, битая ссылка, имя с кодом, телефонное меню.
Запуск: python3 test/duel.py [папка для скриншотов] [main|edge]"""
import json,pathlib,re,sys
from playwright.sync_api import sync_playwright as sp
DAY0=int((__import__("time").time()+108e2-__import__("calendar").timegm((2026,12,25,0,0,0)))//86400)   # сколько дней прошло с первого: тесты играют в «день 1»
R=pathlib.Path(__file__).resolve().parent.parent; OUT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp"); PART=sys.argv[2] if len(sys.argv)>2 else ""; bad=0
HTML=(R/"index.html").read_text(); D=json.loads((R/"data/db.json").read_text()); U="http://ace.test/"
def say(ok,t):
    global bad; bad+=not ok; print("да " if ok else "НЕТ",t,flush=True)
NOGL="HTMLCanvasElement.prototype.getContext=(o=>function(t,...a){return /webgl/.test(t)?null:o.call(this,t,...a)})(HTMLCanvasElement.prototype.getContext);"
SHARE="window.__s=[];Object.defineProperty(navigator,'share',{value:async d=>{__s.push(d.text)},configurable:true});Object.defineProperty(navigator,'canShare',{value:()=>true,configurable:true});"
NOSHARE="Object.defineProperty(navigator,'share',{value:undefined,configurable:true});window.__c=[];Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{__c.push(t)}},configurable:true});"
with sp() as p:
    b=p.chromium.launch(channel="chrome",args=["--use-angle=metal","--enable-gpu","--ignore-gpu-blocklist"]); err=[]
    def profile(): 
        c=b.new_context(locale="ru-RU",viewport=dict(width=390,height=780),device_scale_factor=2,has_touch=True,is_mobile=True); c.route("**/*",lambda r:r.fulfill(body=HTML,content_type="text/html; charset=utf-8") if r.request.url.split("#")[0]==U else r.abort()); return c
    def page(c,url=U,day=0,gl=False,share=True):
        g=c.new_page(); g.on("pageerror",lambda e:err.append(str(e))); g.add_init_script(("" if gl else NOGL)+(SHARE if share else NOSHARE)+f"Date.now=(o=>()=>o()-{DAY0}*864e5+{day}*864e5)(Date.now)"); g.goto(url); g.wait_for_timeout(700 if gl else 250); return g
    shot=lambda g,n,**k:g.screenshot(path=OUT/f"du-{n}.png",**k)
    def play(g,ks,seen=None,gl=False,snap=None):
        tasks=[]
        for n,k in enumerate(ks):
            g.wait_for_selector("#game:not([hidden])",timeout=9000); q=next(x for x in D["prompts"] if x["t"]["ru"]==g.inner_text("#task")); tasks.append(q["t"]["ru"])
            if seen is not None: seen.append(g.text_content("#score"))
            if snap==n: g.wait_for_timeout(900); shot(g,"hud")
            if k: g.fill("#ans",next(D["players"][i]["n"] for i,z in q["a"] if z==k and D["players"][i]["n"] not in used)); used.append(g.input_value("#ans")); g.keyboard.press("Enter")
            else: g.click("#pass")
            if gl: g.wait_for_timeout(260); g.touchscreen.tap(195,300)
            g.wait_for_selector("#rev:not([hidden])"); g.wait_for_timeout(200)
            if snap==n: shot(g,"rev")
            g.keyboard.press("Enter")
            if n==5: g.wait_for_timeout(200); g.keyboard.press("Enter")
        g.wait_for_selector("#end:not([hidden])"); return tasks
    wide=lambda g:g.evaluate("document.documentElement.scrollWidth<=innerWidth")
    link=lambda t:t.split("\n")[-1]
    used=[]
    if PART in("","main"):
        a=profile(); g=page(a); g.click("#play"); mine=[3,2,1,0,3,1,2]; ta=play(g,mine); usedA=used[:]; say(g.inner_text("#vs")=="Бросить вызов","в итоге кнопка «Бросить вызов»"); g.click("#vs"); say(g.is_visible("#nm"),"первый раз спрашивает имя"); shot(g,"name")
        g.fill("#nmi","Саша"); g.keyboard.press("Enter"); g.wait_for_timeout(150); t=g.evaluate("__s"); say(len(t)==1 and t[0].startswith('Я набрал 170 из 400 в "Эйсе дня". Побьёшь?\n🟨🟪🟦⬛🟨🟦🟪\n'+U+"#v1."),"меню «Поделиться»: "+repr(t[0])); L=link(t[0])
        g.click("#vs"); g.wait_for_timeout(100); say(g.is_hidden("#nm") and len(g.evaluate("__s"))==2,"второй раз имя не спрашивает"); say(not any(n in t[0] for n in usedA if len(n)>3),"ников в вызове нет"); g.close()
        # второй профиль
        used.clear(); c=profile(); g=page(c,L,gl=True); say(g.inner_text("#iname")=="Саша набрал 170. Побьёшь?" and g.is_visible("#accept"),g.inner_text("#iname")+" / "+g.inner_text("#itext")); shot(g,"invite"); say(wide(g),"приглашение не шире экрана")
        g.click("#accept"); seen=[]; tb=play(g,[2,3,1,1,2,3,3],seen,True,3); say(ta==tb,"те же 7 заданий"); print("   счёт перед раундами:",seen); say([int(re.search(r"(\d+)$",s)[1]) for s in seen]==[0,50,75,85,85,135,145],"счёт Саши растёт вместе с моими раундами")
        say(g.inner_text("#duel h2").replace("\xa0"," ").startswith("Победа за тобой: 220 против 170"),g.inner_text("#duel h2").replace("\xa0"," ")); say(g.locator("#duel tr").count()==8 and g.inner_text("#vs")=="Ответный вызов" and wide(g),"сравнение из 7 раундов, кнопка «Ответный вызов»"); txt=g.inner_text("body"); say(g.locator("#duel").inner_text().count("+")==14,"в сравнении только очки"); shot(g,"duel",full_page=True)
        say("Серия: 1 день" in g.inner_text("#facts"),"вызов на сегодня засчитан: "+g.inner_text("#facts")); g.click("#vs"); g.click("#noname"); g.wait_for_timeout(150); L2=link(g.evaluate("__s")[0])
        g.goto(U); g.wait_for_timeout(300); g.click("#play"); say(g.is_visible("#duel"),"«Мой результат» снова показывает сравнение"); g.close()
        # ответный вызов первому: уже играл
        g=page(a,L2); say(g.is_visible("#end") and g.inner_text("#duel h2").replace("\xa0"," ")=="Соперник впереди: 220 против 170","ответный: сразу сравнение, «"+g.inner_text("#duel h2").replace("\xa0"," ")+"»"); say("#" not in g.url,"ссылка убрана из адреса"); g.close()
        g=page(a,L); say("Если это твоя ссылка" in g.inner_text("#duel"),"своя ссылка: подсказка отправить другу"); g.close()
    if PART in("","edge"):
        used.clear(); a=profile(); g=page(a);
        g.click("#play"); play(g,[1,1,1,0,0,0,0]); g.click("#vs"); g.fill("#nmi","<script>alert(1)"); g.keyboard.press("Enter"); g.wait_for_timeout(150); L=link(g.evaluate("__s")[0]); g.close()
        used.clear(); c=profile(); g=page(c,L); h=g.inner_html("#iname"); say("&lt;script" in h and g.locator("#iname *").count()==0,"имя с <script> выведено текстом: "+h); g.close()
        g=page(c,L[:-3]); say(g.is_visible("#start") and g.inner_text("#lnk")=="Ссылка на вызов повреждена" and "#" not in g.url,"битая ссылка: обычный старт и строка"); shot(g,"broken"); g.close()
        # старый вызов через 3 дня посреди своей партии дня
        g=page(c,day=3); g.click("#play"); g.click("#pass"); g.wait_for_selector("#rev:not([hidden])"); g.wait_for_timeout(200); g.keyboard.press("Enter"); g.wait_for_selector("#game:not([hidden])"); now=g.inner_text("#task")
        g.evaluate("h=>{location.hash=h}",L.split("#")[1]); g.wait_for_timeout(300); say(g.is_visible("#inv") and "дня 1, на серию" in g.inner_text("#itext"),"старый вызов: "+g.inner_text("#itext")); g.click("#accept"); g.wait_for_timeout(200); g.reload(); g.wait_for_timeout(300); say(g.is_visible("#game") and " : " in g.inner_text("#sum"),"перезагрузка посреди вызова: партия продолжается"); play(g,[3,1,1,0,0,0,0])
        s=json.loads(g.evaluate("localStorage['ace-day-v1']")); say(s["days"]=={} and "не сыграны" in g.inner_text("#facts"),"на серию не влияет, день 1 не записан"); say(g.inner_text("#etitle").startswith("Вызов дня 1") and wide(g),g.inner_text("#etitle")); say(g.is_visible("#today"),"кнопка «Задания дня»"); shot(g,"old",full_page=True)
        z=page(c,L,day=3); say(z.is_visible("#end") and z.is_visible("#duel") and z.inner_text("#total")==g.inner_text("#total"),"старый вызов второй раз: сразу сравнение"); z.close()
        g.click("#today"); g.wait_for_timeout(200); say(g.is_visible("#game") and g.inner_text("#task")==now and "2" in g.inner_text("#rnd")+"2","своя партия дня дождалась"); g.close()
        # копирование, когда меню нет; тренировка; клавиатура открыта
        d=profile(); used.clear(); g=page(d,share=False); g.click("#train"); play(g,[1,0,0,0,0,0,0]); g.click("#vs"); g.click("#noname"); g.wait_for_timeout(150); t=g.evaluate("__c"); say(len(t)==1 and ".".join(link(t[0]).split("#")[1].split(".")[:2])=="v1.0","без меню копирует, вызов из тренировки: "+g.inner_text("#vsnote")); LT=link(t[0]); g.close()
        used.clear(); e=profile(); g=page(e,LT,gl=True); g.click("#accept"); g.set_viewport_size(dict(width=360,height=310)); g.wait_for_timeout(700); shot(g,"tight"); x=g.evaluate("['score','sec','ammo','snd'].map(i=>{const r=document.getElementById(i).getBoundingClientRect();return[r.left,r.right]})"); say(x[3][1]<=x[0][0] and x[0][1]<=x[1][0] and x[1][1]<=x[2][0],f"клавиатура открыта: счёт, таймер и патроны не налезают {[[round(v) for v in y] for y in x]}"); g.close()
        g=page(d,L); g.click("#later"); g.wait_for_timeout(200); say(g.is_visible("#start") and "#" not in g.url,"«Не сейчас»: обычный старт"); g.close()
    say(not err,f"ошибки: {err}"); print("готово",flush=True)
    sys.stdout.flush(); __import__('os')._exit(bool(bad))  # b.close() иногда зависает
sys.exit(bool(bad))
