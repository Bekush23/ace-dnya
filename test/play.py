import json,re
from playwright.sync_api import sync_playwright as sp
DB=json.load(open("data/db.json")); U=__import__("pathlib").Path("index.html").resolve().as_uri()
with sp() as p:
    b=p.chromium.launch(channel="chrome",args=["--no-sandbox","--use-angle=metal","--enable-gpu","--ignore-gpu-blocklist"])
    c=b.new_context(locale="ru-RU",viewport=dict(width=390,height=800),has_touch=True); g=c.new_page(); errs=[]
    g.on("pageerror",lambda e:errs.append(str(e)))
    g.goto(U,wait_until="load"); g.wait_for_timeout(700); g.screenshot(path="/tmp/ace-1.png")
    g.click("#play"); used=set()
    for n in range(7):
        t=g.inner_text("#task"); pr=next(x for x in DB["prompts"] if x["t"]["ru"]==t); print(n+1,t)
        if n==0:
            g.fill("#ans","qwertyzz"); g.keyboard.press("Enter"); print("  ",g.inner_text("#msg")); g.wait_for_timeout(3000); g.screenshot(path="/tmp/ace-2.png")
            s=int(g.inner_text("#sec")); g.reload(); g.wait_for_timeout(300); print("   reload",s,g.inner_text("#sec"),g.inner_text("#task")==t)
        if n==2: g.click("#dbl")
        if n==5: g.click("#pass")
        else:
            i=next(i for i,k in pr["a"][::-1 if n%2==0 else 1] if i not in used); used.add(i); g.fill("#ans",DB["players"][i]["n"]); g.keyboard.press("Enter")
        g.wait_for_selector("#rev:not([hidden])",timeout=8000); print("  ",g.text_content("#word"),g.inner_text("#rt"),"| лента:",g.locator(".s-kill").all_inner_texts())
        if n==2: g.screenshot(path="/tmp/ace-3.png")
        g.wait_for_timeout(200); g.keyboard.press("Enter")
        if n==5: print("  заставка:",g.inner_text("#rt")); g.wait_for_timeout(200); g.keyboard.press("Enter")
    g.wait_for_timeout(400); g.screenshot(path="/tmp/ace-4.png",full_page=True); print(g.inner_text("#total"),g.inner_text("#facts")); g.click("#copy"); print(g.input_value("#copybox"))
    g.reload(); print(g.inner_text("#play")); g.click("#play"); print(g.inner_text("#total"))
    print("overflow",g.evaluate("document.documentElement.scrollWidth-innerWidth"))
    d=b.new_page(locale="ru-RU",viewport=dict(width=1280,height=800)); d.on("pageerror",lambda e:errs.append(str(e))); d.clock.install()
    d.goto(U); d.click("#train"); d.clock.run_for(17000); d.wait_for_timeout(300); d.screenshot(path="/tmp/ace-5.png"); d.clock.run_for(12000); print("timeout:",d.inner_text("#rt"))
    # хранилище закрыто
    x=b.new_context(locale="ru-RU"); x.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw Error('no')}})"); q=x.new_page(); q.on("pageerror",lambda e:errs.append(str(e))); q.goto(U); q.click("#play"); print("no storage:",q.is_visible("#game"))
    print("errors",errs)
    __import__('sys').stdout.flush(); __import__('os')._exit(bool(errs))  # b.close() иногда зависает
