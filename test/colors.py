"""Цвета ответа в «Дыме» и «Трансферах»: верно зелёное, близко жёлтое, мимо тёмное с рамкой. Обе игры с победой или поражением.
Запуск: python3 test/colors.py [папка] [ширина] [ru|en] [win|lose]. ACE_URL=https://... проверяет опубликованный сайт."""
import json,os,pathlib,re,sys
from playwright.sync_api import sync_playwright as sp
R=pathlib.Path(__file__).resolve().parent.parent; a=sys.argv; OUT=pathlib.Path(a[1] if len(a)>1 else "/tmp"); WD=int(a[2]) if len(a)>2 else 390; LG=a[3] if len(a)>3 else "ru"; WIN=(a[4] if len(a)>4 else "win")=="win"
J=lambda f:json.loads((R/f).read_text()); P=J("data/db.json")["players"]; N={p["id"]:p["n"] for p in P}; T=J(f"src/i18n/{LG}.json"); X=J("data/transfers.json"); Q=J("data/smoke.json"); bad=0; CNT={}
for p in P: CNT[p["n"].lower()]=CNT.get(p["n"].lower(),0)+1
OK,NEAR,DARK,ACE,HEAD="rgb(74, 222, 128)","rgb(255, 200, 61)","rgb(23, 26, 56)","rgb(255, 200, 61)","rgb(199, 125, 255)"
def say(ok,t):
    global bad; bad+=not ok; print("да " if ok else "НЕТ",f"[{WD} {LG} {'победа' if WIN else 'поражение'}]",t,flush=True)
lum=lambda c:sum(k*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for k,v in zip((.2126,.7152,.0722),[int(x)/255 for x in re.findall(r"\d+",c)[:3]]))
con=lambda x,y:(max(lum(x),lum(y))+.05)/(min(lum(x),lum(y))+.05)
LIVE=os.environ.get("ACE_URL"); U=LIVE or "http://ace.test/"; HTML=(R/"index.html").read_text()
# день, где в «Трансферах» есть подходящий, но другой игрок
size=lambda i:X["c"][i].count(";")+1; fit=lambda i:{P[X["fit"][i][k]]["id"]:X["fit"][i][k+1] for k in range(0,len(X["fit"][i]),2)}
D=next(i for i in range(3,len(X["order"])) if any(X["free"][i]<v<size(i) and CNT[N[k].lower()]==1 for k,v in fit(i).items()))
with sp() as p:
    b=p.chromium.launch(channel="chrome",args=["--use-angle=metal","--enable-gpu","--ignore-gpu-blocklist"]); m=WD<600; err=[]
    c=b.new_context(locale="ru-RU" if LG=="ru" else "en-US",viewport=dict(width=WD,height=800),device_scale_factor=2 if m else 1,has_touch=m,is_mobile=m)
    if not LIVE: c.route("**/*",lambda r:r.fulfill(body=HTML,content_type="text/html; charset=utf-8"))
    g=c.new_page(); g.on("pageerror",lambda e:err.append(str(e))); g.goto(U); today=g.evaluate("Math.floor((Date.now()+108e5-Date.UTC(2026,11,25))/864e5)+1")
    g.add_init_script(f"Date.now=(o=>()=>o()+{D+1-today}*864e5)(Date.now);window.clip=[];Object.defineProperty(navigator,'clipboard',{{value:{{writeText:async t=>{{clip.push(t)}}}}}});Object.defineProperty(navigator,'share',{{value:undefined}})")
    g.reload(); g.wait_for_timeout(700)
    if LG=="en" and g.locator("[data-lang=en][aria-pressed=true]").count()==0: g.click("[data-lang=en]")
    shot=lambda n,f=False:g.screenshot(path=OUT/f"col-{LG}-{WD}-{'w' if WIN else 'l'}-{n}.png",full_page=f)
    css=lambda s,k="backgroundColor",ps=None:g.evaluate("([s,k,ps])=>getComputedStyle(document.querySelector(s),ps)[k]",[s,k,ps])
    def ans(f,l,n): g.fill(f,n); g.locator(l+" li").filter(has=g.locator("b",has_text=re.compile("^"+re.escape(n)+"$"))).first.click(); g.wait_for_timeout(250)
    LOOK="(e)=>{const s=getComputedStyle(e);return [s.backgroundColor,s.color,s.boxShadow,s.cursor,s.transform,s.filter,s.opacity]}"
    def still(l,what):                     # плашка не кнопка: под курсором не меняется, не нажимается
        l.scroll_into_view_if_needed(); g.mouse.move(1,1); g.wait_for_timeout(200); x=l.evaluate(LOOK); l.hover(force=True); g.wait_for_timeout(250); y=l.evaluate(LOOK)
        say(x==y and y[3] in("auto","default","text") and l.evaluate("e=>!e.closest('button,a,[role=button],[tabindex]')"),f"{what} под курсором не меняется")
    # «Кто в дыму?»
    t=Q["order"][D%len(Q["order"])]; other=[N[i] for i in Q["order"] if CNT[N[i].lower()]==1 and i!=t]; g.click("#play-smoke"); g.wait_for_timeout(400)
    for n in other[:3 if WIN else 7]: ans("#sq","#sl",n)
    g.wait_for_timeout(900); C=g.evaluate("[...document.querySelectorAll('.try dl>div')].map(e=>{const s=getComputedStyle(e);return[+e.className.match(/s(\\d)/)[1],s.backgroundColor,s.color,s.boxShadow,e.querySelector('svg').innerHTML,getComputedStyle(e.querySelector('svg')).stroke]})"); G={k:[x for x in C if x[0]==k] for k in(0,1,2)}
    say(all(G.values()),f"плашек: верно {len(G[2])}, близко {len(G[1])}, мимо {len(G[0])}")
    say(all(x[1]==OK for x in G[2]) and all(x[1]==NEAR for x in G[1]) and all(x[2]==x[5]==DARK for x in G[1]+G[2]),"верно зелёное, близко жёлтое, текст и значок тёмные"); say(all("inset" in x[3] and x[1] not in(OK,NEAR) for x in G[0]) and all(x[3]=="none" for x in G[1]+G[2]),"мимо: тёмная плашка с рамкой")
    say(len({x[4] for x in C})==3 and all(len({x[4] for x in v})==1 for v in G.values()),"три разных значка"); k=min(con(x[1],x[2]) for x in G[1]+G[2]); say(k>=4.5,f"контраст на плашках {k:.1f}:1"); still(g.locator(".try .s1").first,"«близко»"); shot("smoke-hints",True)
    g.locator("#smhelp summary").click(); say(css("#smhelp .s2 i")==OK and css("#smhelp .s1 i")==NEAR and css("#smhelp .s0 i") not in(OK,NEAR) and g.locator("#smhelp .key svg").count()==3,"«Как читать подсказки» в тех же цветах"); g.locator("#smhelp").screenshot(path=OUT/f"col-{LG}-{WD}-{'w' if WIN else 'l'}-help.png"); g.evaluate("scrollTo(0,0)")
    ans("#sq","#sl",N[t] if WIN else other[7]); g.wait_for_selector("#smres:not([hidden])",timeout=9000); g.wait_for_timeout(300); shot("smoke-end"); shot("smoke-end-full",True)
    tag=css(".s-name") if g.locator(".s-name").count() else None; flash=lambda:g.evaluate("[document.querySelector('#gold').classList.contains('right'),document.querySelector('#gold').classList.contains('on'),getComputedStyle(document.querySelector('#gold')).backgroundImage]")
    if WIN: say(tag==OK,f"ник в дыму зелёный: {tag}"); f=flash(); say(f[0] and f[1] and "74, 222, 128" in f[2],"вспышка зелёная")
    else: say(tag not in(OK,NEAR) and not flash()[1],"при поражении ни зелёного ника, ни вспышки")
    g.click("#smshare"); g.wait_for_timeout(100); s=g.evaluate("clip.at(-1)"); rows=s.split("\n")[1:9 if not WIN else 5]; say(all(re.fullmatch("[⬛🟨🟩]{8}",r) for r in rows) and (rows[-1]=="🟩"*8)==WIN and s.count("🟨")>0,"текст: "+" ".join(rows)); g.click("#menu")
    # «Трансферы»
    t=X["order"][D]; F=fit(D); q=next(k for k,v in F.items() if X["free"][D]<v<size(D) and CNT[N[k].lower()]==1); no=[n for n in other if n not in{N[i] for i in F} and n!=N[t]]
    g.click("#play-trans"); g.wait_for_timeout(300); ans("#tq","#tl",N[q]); say(css("#tfused .fits")==NEAR and css("#tfused .fits","color")==DARK and css("#tfmsg","color")==NEAR and T["tf.fits"] in g.inner_text("#tfused") and g.locator("#tfused .fits svg").count()==1,"«Подходит, но загадан другой» жёлтое, со значком"); still(g.locator("#tfused .fits"),"«подходит»"); ans("#tq","#tl",no[0])
    say(g.evaluate("(()=>{const [a,b]=['.fits','li:not(.fits)'].map(s=>document.querySelector('#tfused '+s));return a.querySelector('svg').innerHTML!==b.querySelector('svg').innerHTML})()") and css("#tfused li:not(.fits)") not in(OK,NEAR) and css("#tfmsg","color")!=NEAR,"«мимо» другим значком и без жёлтого"); shot("trans-play",True); before=css("#tfroute .on i")
    if WIN: ans("#tq","#tl",N[t]); g.wait_for_timeout(500); shot("trans-act")
    else:
        for _ in range(size(D)+3):
            if g.is_hidden("#tfnext"): break
            g.click("#tfnext"); g.wait_for_timeout(80)
    g.wait_for_selector("#tfres:not([hidden])",timeout=9000); f=flash(); g.wait_for_timeout(900); shot("trans-end"); shot("trans-end-full",True)
    line=g.evaluate("[...new Set([...document.querySelectorAll('#tfsvg .on')].map(e=>getComputedStyle(e).stroke))]"); pins=g.evaluate("[...new Set([...document.querySelectorAll('#tfroute .on i')].map(e=>getComputedStyle(e).backgroundColor))]")
    if WIN: say(css("#tfroute .end b")==OK and css("#tfroute .end b","color")==DARK and line==pins==[OK],f"ник и маршрут зелёные: {line} {pins}"); say(f[0] and "74, 222, 128" in f[2],"вспышка зелёная")
    else: say(OK not in line+pins+[css("#tfroute .end b")],"при поражении маршрут прежний")
    g.click("#tfshare"); g.wait_for_timeout(150); s=g.evaluate("clip.at(-1)").split("\n"); n=size(D)-X["free"][D]; say(len(s[1])==n and bool(re.fullmatch("⬛⬛🟩⬜*" if WIN else "⬛+",s[1])) and N[t] not in "".join(s),"«Поделиться»: "+" / ".join(s))
    say(before!=OK,"до победы маршрут прежний"); g.click("#menu")
    # статистика и цвета редкости
    g.click("#stat"); bars=lambda n:g.evaluate("n=>[...document.querySelectorAll('#stbox .chart')[n].querySelectorAll('li')].filter(e=>+e.querySelector('b').textContent).map(e=>[e.className,getComputedStyle(e.querySelector('i')).backgroundColor])",n); z=bars(0)+bars(1); say(len(z)==2 and all((y==OK)==WIN and (x!="x")==WIN for x,y in z),f"столбцы статистики: {z}"); shot("stats",True)
    r=g.evaluate("['ace','head','hit','main'].map(k=>getComputedStyle(document.documentElement).getPropertyValue('--'+k).trim())"); say(r==["#ffc83d","#c77dff","#5b9dff","#ffd27a"],f"цвета редкости и кнопок прежние {r}"); say(not err,f"ошибки: {err[:3]}"); sys.stdout.flush(); os._exit(bool(bad))
