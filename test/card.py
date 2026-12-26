"""Картинка результата: создаётся, нужного размера, скачивается, без чужих сайтов; при печати на ней нет ников.
Запуск: python3 test/card.py [папка]"""
import json,pathlib,re,sys
from playwright.sync_api import sync_playwright as sp
from _ui import go,train,arch
R=pathlib.Path(__file__).resolve().parent.parent; OUT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp"); fails=0
DB=json.loads((R/"data/db.json").read_text())
SPY="window.__t=[];const F=CanvasRenderingContext2D.prototype.fillText;CanvasRenderingContext2D.prototype.fillText=function(t,...a){__t.push(t);return F.call(this,t,...a)}"
NOGL="HTMLCanvasElement.prototype.getContext=(o=>function(t,...a){return /webgl/.test(t)?null:o.call(this,t,...a)})(HTMLCanvasElement.prototype.getContext)"
with sp() as p:
    b=p.chromium.launch(channel="chrome",args=["--use-angle=metal","--enable-gpu","--ignore-gpu-blocklist"])
    for name,w,nogl in(("phone",390,0),("desktop",1280,0),("flat",390,1)):
        c=b.new_context(locale="ru-RU",viewport=dict(width=w,height=780),device_scale_factor=2,accept_downloads=True); g=c.new_page(); web=[]; err=[]; g.on("request",lambda q:q.url.startswith("http") and web.append(q.url)); g.on("pageerror",lambda e:err.append(str(e))); g.add_init_script(SPY); nogl and g.add_init_script(NOGL)
        g.goto((R/"index.html").as_uri()); g.wait_for_timeout(600); go(g); mine=[]
        for n,k in enumerate((3,2,1,0,3,1,2)):
            g.wait_for_selector("#game:not([hidden])"); t=g.inner_text("#task"); q=next(x for x in DB["prompts"] if x["t"]["ru"]==t)
            if n==4: g.click("#dbl")
            if k: a=next((i for i,z in q["a"] if z==k and DB["players"][i]["n"] not in mine),None) or next(i for i,z in q["a"] if DB["players"][i]["n"] not in mine); mine.append(DB["players"][a]["n"]); g.fill("#ans",mine[-1]); g.keyboard.press("Enter")
            else: g.click("#pass")
            if not nogl: g.wait_for_timeout(250); g.mouse.click(5,300)
            g.wait_for_selector("#rev:not([hidden])"); g.wait_for_timeout(200); g.keyboard.press("Enter")
            if n==5: g.wait_for_timeout(200); g.keyboard.press("Enter")
        g.wait_for_selector("#end:not([hidden])"); g.click("#pic"); g.wait_for_selector("#card:not([hidden])"); g.wait_for_timeout(200); size=g.evaluate("[cimg.naturalWidth,cimg.naturalHeight]"); txt=g.evaluate("__t")
        with g.expect_download() as d: g.click("#csave")
        d.value.save_as(OUT/f"card-{name}.png"); g.locator("#card").scroll_into_view_if_needed(); g.screenshot(path=OUT/f"cardpage-{name}.png")
        ok=size==[1080,1350] and not web and not err and not any(m in " ".join(txt).split() for m in mine) and g.evaluate("document.documentElement.scrollWidth<=innerWidth")
        fails+=not ok; print("да " if ok else "НЕТ",name,size,d.value.suggested_filename,"текст:",txt,"сайты:",web,err); c.close()
    sys.stdout.flush(); __import__('os')._exit(bool(fails))  # b.close() иногда зависает
sys.exit(bool(fails))
