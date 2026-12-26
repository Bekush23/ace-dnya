"""Один браузер, три версии: старая игра -> новая -> база пересобрана (порядок перевёрнут). Старая версия лежит в test/fixtures.
Запуск: python3 test/saves.py [папка для скриншотов]"""
import gzip,json,pathlib,sys
from playwright.sync_api import sync_playwright as sp
from _ui import go,train,arch
DAY0=int((__import__("time").time()+108e2-__import__("calendar").timegm((2026,12,25,0,0,0)))//86400)   # сколько дней прошло с первого: тесты играют в «день 1»
R=pathlib.Path(__file__).resolve().parent.parent; OUT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp"); bad=0
def say(ok,t):
    global bad; bad+=not ok; print("да " if ok else "НЕТ",t)
OLD=gzip.decompress((R/"test/fixtures/old-index.html.gz").read_bytes()).decode(); NEW=(R/"index.html").read_text(); D=json.loads((R/"data/db.json").read_text())
n=len(D["players"]); D2=dict(D,players=[dict(id=9000000,n="novichok")]+D["players"][::-1],prompts=[{**p,"a":[[n-i,t] for i,t in p["a"]]} for p in D["prompts"][::-1]])
js=lambda d:json.dumps(d,ensure_ascii=False,separators=(",",":")).replace("</","<\\/"); was=NEW[NEW.index('const DB=')+9:NEW.index(',OLD=')]; assert [dict(id=x[0],n=x[1],**(x[2] if len(x)>2 else {})) for x in json.loads(was)['players']]==D['players']; REB=NEW.replace(was,js(D2))
NOGL="HTMLCanvasElement.prototype.getContext=(o=>function(t,...a){return /webgl/.test(t)?null:o.call(this,t,...a)})(HTMLCanvasElement.prototype.getContext);"
with sp() as p:
    b=p.chromium.launch(channel="chrome"); c=b.new_context(locale="ru-RU",viewport=dict(width=390,height=780),device_scale_factor=2); html=[OLD]; day=[0]; err=[]
    c.route("**/*",lambda r:r.fulfill(body=html[0],content_type="text/html; charset=utf-8") if r.request.url=="http://ace.test/" else r.abort())
    def page():
        g=c.new_page(); g.on("pageerror",lambda e:err.append(str(e))); g.add_init_script(NOGL+f"Date.now=(o=>()=>o()-{DAY0}*864e5+{day[0]}*864e5)(Date.now)"); g.goto("http://ace.test/"); g.wait_for_timeout(300); return g
    def play(g,ks):
        for k in ks:
            g.wait_for_selector("#game:not([hidden])",timeout=8000); q=next(x for x in D["prompts"] if x["t"]["ru"]==g.inner_text("#task"))
            if k: g.fill("#ans",next(D["players"][i]["n"] for t in(k,2,1) for i,z in q["a"] if z==t)); g.keyboard.press("Enter")
            else: g.click("#pass")
            g.wait_for_selector("#rev:not([hidden])")
            g.wait_for_timeout(200); g.keyboard.press("Enter"); g.wait_for_timeout(200)
            if g.is_visible("#rev") and g.inner_text("#rt")=="Последний раунд": g.keyboard.press("Enter")
    rows=lambda g:g.eval_on_selector_all("#list .line","a=>a.map(b=>b.innerText.replace(/\\s+/g,' '))")
    g=page(); go(g); play(g,[3,2,1,0,3,1,2]); g.wait_for_selector("#end:not([hidden])"); r1=rows(g); t1=g.inner_text("#total"); g.close()
    day[0]=1; g=page(); go(g); play(g,[1,2,3]); g.wait_for_selector("#game:not([hidden])"); task=g.inner_text("#task"); s1=g.inner_text("#sum"); g.close()
    html[0]=NEW; g=page(); say(g.is_visible("#game") and g.inner_text("#task")==task and g.inner_text("#sum")==s1,"новая версия продолжает партию с 4-го раунда, счёт "+s1)
    raw=json.loads(g.evaluate("localStorage['ace-day-v1']")); say(raw["f"]==2 and all("i" not in x for x in raw["days"]["1"]),"в сохранении постоянные id"); say(json.loads(g.evaluate("localStorage['ace-day-v1-old']"))["v"]=="62b959fc","копия прежнего сохранения осталась"); play(g,[2]); g.close()
    html[0]=REB; g=page(); say(g.is_visible("#game"),"пересобранная база: партия идёт дальше"); play(g,[1,3,2]); g.wait_for_selector("#end:not([hidden])"); say("Серия: 2 дня" in g.inner_text("#facts"),g.inner_text("#facts")); g.screenshot(path=OUT/"saves-day2.png",full_page=True); g.close()
    for name,h in(("новая версия",NEW),("пересобранная база",REB)):
        html[0]=h; day[0]=0; g=page(); go(g); say(rows(g)==r1 and g.inner_text("#total")==t1,name+f": день 1 тот же, {t1} очков, 7 строк с никами"); say(g.locator("#list mark").count()>0 or g.locator("#list .more:not([hidden])").count()==1,name+": разбор открывается"); g.screenshot(path=OUT/"saves-day1.png",full_page=True); g.close()
    say(not err,f"ошибки: {err}")
    sys.stdout.flush(); __import__('os')._exit(bool(bad))  # b.close() иногда зависает
sys.exit(bool(bad))
