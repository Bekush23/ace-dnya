"""Выход, меню, следующий режим, итог дня, статистика, «Ошибка в данных»: все три режима подряд с победой или поражением.
Запуск: python3 test/nav.py [папка] [ширина] [ru|en] [win|lose]. ACE_URL=https://... проверяет опубликованный сайт."""
import json,os,pathlib,re,sys,urllib.parse
from playwright.sync_api import sync_playwright as sp
from _ui import go
R=pathlib.Path(__file__).resolve().parent.parent; a=sys.argv; OUT=pathlib.Path(a[1] if len(a)>1 else "/tmp"); WD=int(a[2]) if len(a)>2 else 390; LG=a[3] if len(a)>3 else "ru"; WIN=(a[4] if len(a)>4 else "win")=="win"
J=lambda f:json.loads((R/f).read_text()); D=J("data/db.json"); P=D["players"]; N={p["id"]:p["n"] for p in P}; T=J(f"src/i18n/{LG}.json"); X=J("data/transfers.json"); Q=J("data/smoke.json"); bad=0
CNT={}
for p in P: CNT[p["n"].lower()]=CNT.get(p["n"].lower(),0)+1
def say(ok,t):
    global bad; bad+=not ok; print("да " if ok else "НЕТ",f"[{WD} {LG} {'победа' if WIN else 'поражение'}]",t,flush=True)
LIVE=os.environ.get("ACE_URL"); U=LIVE or "http://ace.test/"; HTML=(R/"index.html").read_text(); W="http://before.test/"
with sp() as p:
    b=p.chromium.launch(channel="chrome",args=["--use-angle=metal","--enable-gpu","--ignore-gpu-blocklist"]); m=WD<600; err=[]
    c=b.new_context(locale="ru-RU" if LG=="ru" else "en-US",viewport=dict(width=WD,height=800),device_scale_factor=2 if m else 1,has_touch=m,is_mobile=m)
    c.route("**/*",lambda r:r.continue_() if LIVE and r.request.url.startswith(U) else r.fulfill(body=HTML if r.request.url.startswith(U) else "<p>before</p>",content_type="text/html; charset=utf-8"))
    g=c.new_page(); g.on("pageerror",lambda e:err.append(str(e))); g.add_init_script("Date.now=(o=>()=>o()+3*864e5)(Date.now);window.clip=[];Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{clip.push(t)}}});Object.defineProperty(navigator,'share',{value:undefined})")
    g.goto(W); g.goto(U); g.wait_for_timeout(700); shot=lambda n,f=False:g.screenshot(path=OUT/f"nav-{LG}-{WD}-{'w' if WIN else 'l'}-{n}.png",full_page=f)
    vis=lambda s:g.is_visible(s); wide=lambda:g.evaluate("document.documentElement.scrollWidth<=innerWidth"); box=lambda s:g.locator(s).first.bounding_box()
    def cut(): return g.evaluate("[...document.querySelectorAll('button,h2,dt,dd,#derows span,.st')].filter(e=>e.checkVisibility()&&(e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!='inline'||e.getBoundingClientRect().right>innerWidth+1)).map(e=>(e.id||e.tagName)+':'+e.textContent.slice(0,30))")
    if LG=="en" and not vis("[data-lang=en][aria-pressed=true]"): g.click("[data-lang=en]")
    day=g.evaluate("Math.floor((Date.now()+108e5-Date.UTC(2026,11,25))/864e5)+1")
    # меню
    B=[x.bounding_box() for x in g.locator(".mode").all()]; say(len(B)==3 and max(x["y"]+x["height"] for x in B)<=800 and cut()==[] and wide(),f"три режима видны без прокрутки, низ {max(x['y']+x['height'] for x in B):.0f} {cut()}")
    say(len({round(x["y"]) for x in B})==(3 if m else 1),"строками" if m else "в один ряд"); say(g.locator("#start [id^=train],#start [id^=arch]").count()==0 and T["de.n"].replace("{n}","0")==g.inner_text("#dayn"),g.inner_text("#dayn")); shot("menu")
    def back(name):
        g.go_back(); g.wait_for_timeout(250); say(vis("#start") and g.url.startswith(U),"«Назад» ведёт в меню: "+name)
    for s,n in(("#play","7 раундов"),("#play-smoke","дым"),("#play-trans","трансферы"),("#alb","коллекция"),("#stat","статистика")): g.click(s); g.wait_for_timeout(250); say(not vis("#start") and vis("#menu"),"открылось: "+n); back(n)
    go(g); g.wait_for_selector("#game:not([hidden])"); g.wait_for_timeout(400); back("посреди раунда"); go(g)
    # «7 раундов»
    used=[]
    for n in range(7):
        g.wait_for_selector("#game:not([hidden])",timeout=9000); q=next(x for x in D["prompts"] if x["t"][LG]==g.inner_text("#task"))
        if WIN: i=next(i for i,z in q["a"] if z==[1,2,3][n%3] and P[i]["n"] not in used and CNT[P[i]["n"].lower()]==1); used.append(P[i]["n"]); g.fill("#ans",P[i]["n"]); g.keyboard.press("Enter")
        else: g.click("#pass")
        g.wait_for_selector("#rev:not([hidden])",timeout=9000); g.wait_for_timeout(250)
        if n<2:
            for s in("#rres","#rt","#rnew"):
                if vis(s): x=g.evaluate("s=>{const q=document.createRange();q.selectNodeContents(document.querySelector(s));const r=q.getBoundingClientRect();return r.left+r.width/2}",s); say(abs(x-WD/2)<8,f"подпись {s} по центру: {x:.0f} из {WD/2:.0f}")
            if n==0: shot("rev")
        g.keyboard.press("Enter")
        if n==5: g.wait_for_timeout(250); g.keyboard.press("Enter")
    def end(sec,name,following):
        g.wait_for_timeout(600); k=g.locator(sec+" .tomenu:visible"); say(k.count()==2 and k.first.inner_text()==T["tomenu"],name+": «В меню» под результатом и внизу"); say(following in g.inner_text(sec+" .nxt"),"дальше: "+g.inner_text(sec+" .nxt").replace("\n"," ")); say(cut()==[] and wide(),f"помещается {cut()}")
        shot(name,True); g.evaluate("scrollTo(0,document.body.scrollHeight)"); g.wait_for_timeout(150); x=box("#menu"); say(vis("#menu") and 0<=x["y"]<60 and g.evaluate("r=>document.elementFromPoint(r.x+r.width/2,r.y+r.height/2).closest('#menu')!=null",x),"«Меню» на экране внизу страницы"); g.evaluate("scrollTo(0,0)")
    def bug(sec,nick):
        h=g.locator(sec+" .bug").first.get_attribute("href"); z=urllib.parse.parse_qs(urllib.parse.urlparse(h).query); say(h.startswith("https://github.com/Bekush23/ace-dnya/issues/new?") and nick in z["title"][0] and nick in z["body"][0],"«Ошибка в данных»: "+z["title"][0])
    g.wait_for_selector("#end:not([hidden])"); end("#end","ace",T["sm.name"]); g.locator("#list .line").first.click(); bug("#end",used[0] if WIN else T["none"])
    # «Кто в дыму?»
    g.click("#end .nxt"); g.wait_for_timeout(400); t=Q["order"][day-1]; other=[N[i] for i in Q["order"][20:60] if CNT[N[i].lower()]==1 and i!=t]
    def ans(f,l,n): g.fill(f,n); g.locator(l+" li").filter(has=g.locator("b",has_text=re.compile("^"+re.escape(n)+"$"))).first.click(); g.wait_for_timeout(250)
    if WIN: ans("#sq","#sl",other[0]); ans("#sq","#sl",N[t])
    else:
        for n in other[:8]: ans("#sq","#sl",n)
    g.wait_for_selector("#smres:not([hidden])",timeout=9000); end("#smoke","smoke",T["tf.name"]); bug("#smoke",N[t])
    g.locator("#smoke .low").click(); say(vis("#start") and g.inner_text("#dayn")==T["de.n"].replace("{n}","2") and not vis("#daygo"),g.inner_text("#dayn"))
    # «Трансферы»
    g.click("#play-trans"); t=X["order"][day-1]; free=X["free"][day-1]; size=X["c"][day-1].count(";")+1; say(g.locator("#tfroute li.free").count()==free and g.inner_text("#tfpts")==T["tf.worth"].replace("{n}","100"),f"бесплатных команд {free}, первая платная стоит 100")
    for _ in range(0 if WIN else size-free-1): g.click("#tfnext"); g.wait_for_timeout(80)
    if WIN: ans("#tq","#tl",N[t])
    else:
        F={P[X["fit"][day-1][i]]["id"] for i in range(0,len(X["fit"][day-1]),2)}
        for n in [n for n in other if n not in {N[i] for i in F} and n!=N[t]][:3]: ans("#tq","#tl",n)
    g.wait_for_selector("#tfres:not([hidden])",timeout=9000); end("#trans","trans",T["de.open"]); bug("#trans",N[t])
    # итог дня
    g.click("#trans .nxt"); g.wait_for_selector("#depic:not([hidden])"); g.wait_for_timeout(200); tot=int(g.inner_text("#den")); L=[int(re.search(r"\d+",x).group()) for x in g.locator("#derows strong").all_inner_texts()]; say(sum(L)==tot and len(L)==3 and (tot>200 if WIN else tot==0) and cut()==[] and wide(),f"итог дня {tot} = {L} {cut()}"); shot("day",True)
    K=g.evaluate("[...document.querySelectorAll('#derows li')].map(l=>[...l.querySelectorAll('.cells i')].map(e=>getComputedStyle(e).backgroundColor))"); GR="rgb(74, 222, 128)"; RAR=["rgb(91, 157, 255)","rgb(199, 125, 255)","rgb(255, 200, 61)"]; say(GR not in K[0] and [GR in K[1],GR in K[2]]==[WIN,WIN] and not any(x in RAR for x in K[1]+K[2]) and (set(K[0])==set(RAR))==WIN,"клетки итога: в «7 раундах» цвета редкости, в остальных угадано зелёным")
    g.click("#decopy"); s=g.evaluate("clip.at(-1)"); say(len(s.split("\n"))>=4 and not any(n in s for n in used+[N[t],N[Q["order"][day-1]]]) and str(tot) in s,"текст без ников: "+s.replace("\n"," / ")); back("итог дня")
    say(vis("#daygo") and g.inner_text("#dayn")==T["de.n"].replace("{n}","3") and cut()==[] and max(x.bounding_box()["y"]+x.bounding_box()["height"] for x in g.locator(".mode").all())<=800,f"{g.inner_text('#dayn')}, режимы видны {cut()}"); shot("menu3")
    g.click("#stat"); say(g.locator("#stbox .stat").count()==3 and g.locator("#stbox .chart").count()==2 and cut()==[] and wide(),f"статистика {cut()}"); shot("stats",True)
    v=g.locator("#stbox .stat").nth(1).locator("dd").all_inner_texts(); say(v[1].startswith("1" if WIN else "0"),f"дым в статистике: {v}")
    g.click("#menu"); g.click("#alb"); x=[x["y"]+x["height"] for x in [box("#top")]][0]; say(box("#col h2")["y"]>=x-1 and wide(),f"заголовок коллекции ниже кнопок: {box('#col h2')['y']:.0f} и {x:.0f}"); h=[int(re.search(r"\d+",re.sub(r"^.*\n","",z)).group()) for z in g.locator("#groups .g").all_inner_texts()]; say(vis("#gempty") and not vis("#groups0") and h==sorted(h,reverse=True),f"начатые сверху {h[:5]}, {g.inner_text('#gempty')}"); shot("col")
    g.click("#gempty"); say(vis("#groups0"),"пустые раскрываются"); g.click("#menu")
    g.reload(); g.wait_for_timeout(400); say(vis("#start") and vis("#daygo"),"после перезагрузки день закрыт")
    g.go_back(); g.wait_for_timeout(300); say(g.url==W,"из меню «Назад» уходит с сайта: "+g.url)
    say(not err,f"ошибки: {err[:3]}"); sys.stdout.flush(); os._exit(bool(bad))
