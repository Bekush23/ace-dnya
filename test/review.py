"""Полная партия на ширине 390: до конца 7-го раунда других верных ников на странице нет, в итоге разбор есть у всех раундов.
Запуск: python3 test/review.py [папка для скриншотов]"""
import json,pathlib,re,sys
from playwright.sync_api import sync_playwright as sp
from _ui import go,train,arch
R=pathlib.Path(__file__).resolve().parent.parent; OUT=sys.argv[1] if len(sys.argv)>1 else None; U=(R/"index.html").as_uri()
DB=json.loads((R/"data/db.json").read_text()); N=lambda i:DB["players"][i]["n"]; W=["Мимо","Попадание","Хедшот","Эйс"]; fails=[]
def ok(v,name):
    print("да " if v else "НЕТ",name); v or fails.append(name)
# весь текст документа, включая скрытое и атрибуты, кроме кода
TEXT="""()=>{const c=document.body.cloneNode(true);c.querySelectorAll('script,style,.s-hud').forEach(e=>e.remove());return [...c.querySelectorAll('*')].flatMap(e=>[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.data).concat([...e.attributes].map(a=>a.value))).join('\\n')+'\\n'+[...document.querySelectorAll('.s-kill b')].map(e=>e.textContent).join('\\n')}"""
def leaks(g,base,prs,mine):
    t=g.evaluate(TEXT)
    for p in prs: t=t.replace(p["t"]["ru"],"")
    return sorted({N(i) for p in prs for i,_ in p["a"] if N(i) not in mine and N(i) not in base and re.search(r"(?<!\w)"+re.escape(N(i))+r"(?!\w)",t)})
def shot(g,n,**k): OUT and g.screenshot(path=f"{OUT}/rv-{n}.png",**k)
def party(b,kind,passes):
    c=b.new_context(locale="ru-RU",viewport=dict(width=390,height=760),has_touch=True,is_mobile=True,device_scale_factor=2); g=c.new_page(); g.on("pageerror",lambda e:fails.append(str(e)))
    g.goto(U); g.wait_for_timeout(700); base=g.evaluate(TEXT); (go if kind=="day" else train)(g); mine=set(); rounds=[]; bad=set(); used=set()
    for n in range(7):
        g.wait_for_selector("#game:not([hidden])",timeout=9000); t=g.inner_text("#task"); p=next(x for x in DB["prompts"] if x["t"]["ru"]==t); bad|=set(leaks(g,base,[p],mine))
        if n in passes: g.click("#pass"); i=None; k=0
        else:
            i,k=next((i,k) for i,k in p["a"][::-1 if n%2 else 1] if N(i) not in mine); g.fill("#ans",N(i)); mine.add(N(i)); g.keyboard.press("Enter")
        g.wait_for_selector("#rev:not([hidden])",timeout=9000); rounds.append((p,i,k)); g.wait_for_timeout(200); bad|=set(leaks(g,base,[x[0] for x in rounds],mine))
        if n in (1,2) and kind=="day": shot(g,f"round{n+1}")
        if kind=="day" and n==0:
            v=g.evaluate("()=>new Promise(r=>{const t=performance.now();const f=()=>document.getElementById('game').hidden?requestAnimationFrame(f):r(performance.now()-t);f()})"); ok(1500<v<2100,f"следующий раунд сам через 2 с (замер с 0,2 с: {v/1000:.2f})")
        elif kind=="day" and n==3:
            g.reload(); g.wait_for_timeout(500); ok(g.is_visible("#game") and g.inner_text("#task")!=t and g.locator("#mk .now").count()==1 and g.locator("#mk li:not([class=''])").count()==5,"перезагрузка между раундами: сразу раунд 5"); bad|=set(leaks(g,base,[x[0] for x in rounds],mine))
        elif n%2: g.keyboard.press("Enter")
        else: g.touchscreen.tap(195,300)
        if n==5: g.wait_for_timeout(200); ok(g.inner_text("#rt")=="Последний раунд" and g.is_hidden("#game"),"заставка «Последний раунд»"); kind=="day" and shot(g,"last")
    g.wait_for_selector("#end:not([hidden])"); ok(not bad,f"{kind}: до итога других верных ников нет {sorted(bad)[:5]}"); check(g,rounds,kind); return g,rounds
def check(g,rounds,kind):
    g.wait_for_timeout(200); pts=[0 if i is None else [0,10,25,50][k] for _,i,k in rounds]; want=next((n for n,x in enumerate(rounds) if x[1] is None),pts.index(min(pts)))
    st=g.evaluate("[...document.querySelectorAll('#list .line')].map(b=>b.getAttribute('aria-expanded'))"); ok([n for n,v in enumerate(st) if v=="true"]==[want],f"{kind}: сразу раскрыт раунд {want+1}")
    if kind=="day": shot(g,"end")
    good=True; jump=0; wide=0
    for n,(p,i,k) in enumerate(rounds):
        line=g.locator("#list .line").nth(n); line.scroll_into_view_if_needed(); y=line.bounding_box()["y"]
        if st[n]!="true": line.click()
        g.wait_for_timeout(60); jump=max(jump,abs(line.bounding_box()["y"]-y)); box=g.locator(f"#more{n}"); gr=box.locator(".groups > div")
        for d in gr.all():
            tier=W.index(d.locator("dt").inner_text()); right={N(a) for a,q in p["a"] if q==tier}; got=d.locator("dd").inner_text().split(", ")
            good&=set(got)<=right and len(got)==min(5,len(right))
        good&=gr.count()==len({q for _,q in p["a"]}) and (i is None or box.locator(".groups mark").all_inner_texts()==[N(i)]) and (i is not None or box.locator("mark").count()==0)
        if kind=="day" and n==1: line.evaluate("e=>scrollTo(0,e.getBoundingClientRect().top+scrollY-12)"); shot(g,"open")
        b=box.locator("button"); b.scroll_into_view_if_needed(); y=b.bounding_box()["y"]; b.click(); g.wait_for_timeout(60); jump=max(jump,abs(b.bounding_box()["y"]-y))
        for d in box.locator(".full > div").all(): 
            tier=W.index(d.locator("dt").inner_text().split(":")[0]); right={N(a) for a,q in p["a"] if q==tier}; good&=set(d.locator("dd").inner_text().split(", "))==right
        if kind=="day" and n==1: shot(g,"full")
        wide=max(wide,g.evaluate("document.documentElement.scrollWidth-innerWidth"))
    ok(good,f"{kind}: разбор и полный список верны у всех {len(rounds)} раундов"); ok(jump<1,f"{kind}: при открытии ничего не прыгает ({jump:.1f} px)"); ok(wide<=0,f"{kind}: не шире экрана")
with sp() as p:
    b=p.chromium.launch(channel="chrome",args=["--use-angle=metal","--enable-gpu","--ignore-gpu-blocklist"])
    g,rounds=party(b,"day",(2,5)); g.click("#copy"); t=g.input_value("#copybox"); print(t); ok(not re.search(r"[A-Za-z]",t) and not any(N(i) in t for _,i,_ in rounds if i is not None),"в тексте для друзей ников нет")
    g.reload(); g.wait_for_timeout(500); go(g); check(g,rounds,"возврат к результату")
    party(b,"train",())
    print("ошибки:",fails); sys.stdout.flush(); __import__('os')._exit(bool(fails))  # b.close() иногда зависает
print("ошибки:",fails); sys.exit(bool(fails))
