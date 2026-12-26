"""Коллекция в браузере: открытие игроков, итог, разделы, собранный состав, перенос между профилями, закрытое хранилище.
Запуск: python3 test/album.py [папка для скриншотов]"""
import json,pathlib,re,sys
from playwright.sync_api import sync_playwright as sp
from _ui import go,train,arch
DAY0=int((__import__("time").time()+108e2-__import__("calendar").timegm((2026,12,25,0,0,0)))//86400)   # сколько дней прошло с первого: тесты играют в «день 1»
R=pathlib.Path(__file__).resolve().parent.parent; OUT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp"); bad=0
HTML=(R/"index.html").read_text(); D=json.loads((R/"data/db.json").read_text()); U="http://ace.test/"; P=D["players"]; K="ace-day-v1"
def say(ok,t):
    global bad; bad+=not ok; print("да " if ok else "НЕТ",t,flush=True)
NOGL="HTMLCanvasElement.prototype.getContext=(o=>function(t,...a){return /webgl/.test(t)?null:o.call(this,t,...a)})(HTMLCanvasElement.prototype.getContext);"
CLOSED="Object.defineProperty(window,'localStorage',{get(){throw Error('no')}});"
with sp() as p:
    b=p.chromium.launch(channel="chrome",args=["--use-angle=metal","--enable-gpu","--ignore-gpu-blocklist"]); err=[]
    def profile(w=390):
        c=b.new_context(locale="ru-RU",viewport=dict(width=w,height=780),device_scale_factor=2,has_touch=w<500,is_mobile=w<500); c.route("**/*",lambda r:r.fulfill(body=HTML,content_type="text/html; charset=utf-8") if r.request.url==U else r.abort()); return c
    def page(c,js="",day=0,gl=False):
        g=c.new_page(); g.on("pageerror",lambda e:err.append(str(e))); g.add_init_script(("" if gl else NOGL)+js+f"Date.now=(o=>()=>o()-{DAY0}*864e5+{day}*864e5)(Date.now)"); g.goto(U); g.wait_for_timeout(700 if gl else 250); return g
    shot=lambda g,n,**k:g.screenshot(path=OUT/f"al-{n}.png",**k)
    wide=lambda g:g.evaluate("document.documentElement.scrollWidth<=innerWidth")
    st=lambda g:json.loads(g.evaluate(f"localStorage['{K}']"))
    def play(g,ks,used,gl=False):
        new=[]
        for n,k in enumerate(ks):
            g.wait_for_selector("#game:not([hidden])",timeout=9000); q=next(x for x in D["prompts"] if x["t"]["ru"]==g.inner_text("#task"))
            if k: i=next(i for i,z in q["a"] if z==k and P[i]["n"] not in used); used.append(P[i]["n"]); g.fill("#ans",P[i]["n"]); g.keyboard.press("Enter")
            else: g.click("#pass")
            if gl: g.wait_for_timeout(260); g.touchscreen.tap(195,300)
            g.wait_for_selector("#rev:not([hidden])"); new.append(g.is_visible("#rnew")); g.wait_for_timeout(200)
            if gl and n==1: shot(g,"new")
            g.keyboard.press("Enter")
            if n==5: g.wait_for_timeout(200); g.keyboard.press("Enter")
        g.wait_for_selector("#end:not([hidden])"); return new
    a=profile(); g=page(a,gl=True); say(g.inner_text("#alb")=="Коллекция","кнопка на старте"); g.click("#alb"); say("0" in g.inner_text("#facts3") and g.locator("#groups>li,#groups0>li").count()>60,"пустая коллекция открывается"); say(g.is_hidden("#back") and g.is_hidden("#groups0"),"пустые свёрнуты"); g.click("#menu"); say(g.is_visible("#start"),"назад на старт")
    go(g); u=[]; new=play(g,[3,2,1,0,3,1,2],u,True); say(new==[True]*3+[False]+[True]*3,f"«Новый в коллекции» после раундов: {new}")
    t=g.inner_text("#gtext"); say(re.match(r"\+6 новых, до полного состава .+ осталось \d+$",t) is not None,"итог: "+t); shot(g,"end")
    g.click("#alb2"); say(re.sub(r"\s+"," ",g.inner_text("#facts3")).startswith("игроков 6 эйса 2 "),"сводка: "+re.sub(r"\s+"," ",g.inner_text("#facts3")))
    for k,n in(("teams","Команды"),("lands","Страны"),("majors","Чемпионы")):
        g.click(f"#tabs [data-k={k}]"); r=[[int(v) for v in re.search(r"(\d+) из (\d+)",x).groups()] for x in g.locator("#groups .g").all_inner_texts()]; l=[x for x,y in r if 0<x<y]; say(l==sorted(l,reverse=True) and all(x for x,y in r[:len(l)]) and wide(g),f"{n}: {len(r)}, сверху где собрано больше: {l[:4]}")
    # утечек нет: ники неоткрытых не попадают на страницу
    g.click("#tabs [data-k=teams]"); g.evaluate("document.querySelectorAll('#groups .g').forEach(b=>b.click())"); html=g.evaluate("(()=>{const c=document.getElementById('groups').cloneNode(true);c.querySelectorAll('.g').forEach(e=>e.remove());return c.innerHTML})()"); names=set(re.findall(r"<b>(.*?)</b>",html)); say(names<=set(u) and "id=" not in html,f"в разделах видны только мои ники: {sorted(names)}")
    say(g.locator(".shut svg").count()>1000 and wide(g),"остальные силуэтом с «?»"); g.reload(); g.wait_for_timeout(300); say(g.inner_text("#alb")=="Коллекция: 6","после перезагрузки: "+g.inner_text("#alb"))
    g.click("#alb"); g.click("#tabs [data-k=majors]"); g.locator("#groups .g").nth(0).click(); g.locator("#groups .g").nth(3).click(); g.wait_for_timeout(100); shot(g,"shut"); g.click("#menu")
    # тренировка тоже считается, повтор не новый
    train(g); play(g,[1,1,1,1,1,1,1],[]); n1=len(st(g)["col"]); say(n1>6,f"тренировка пополнила: {n1}"); g.close()
    # собранный состав
    full=lambda name:[x["id"] for x in P if D["teams"].index(name) in x.get("t",[])]
    g=page(a); g.evaluate("""([k,ids])=>{const s=JSON.parse(localStorage[k]);ids.forEach((i,n)=>s.col[i]??={b:1+n%3,n:{[s.dev]:[1+n%4,n%3===2?1:0]}});localStorage[k]=JSON.stringify(s)}""",[K,full("Vitality")+full("NAVI")[:-2]]); g.reload(); g.wait_for_timeout(300); g.click("#alb"); f=g.locator("#groups>li").first
    say("Vitality" in f.inner_text() and f.locator(".stamp.pop").count()==1,"собранная команда сверху, отметка с анимацией: "+re.sub(r"\s+"," ",f.inner_text())); g.wait_for_timeout(600); g.locator("#groups .g",has_text="NAVI").first.click(); g.wait_for_timeout(100); shot(g,"col",full_page=False); g.locator("#groups .g",has_text="NAVI").first.scroll_into_view_if_needed(); g.evaluate("scrollBy(0,430)"); shot(g,"cards"); say(wide(g),"карточки не шире 390")
    g.click("#tabs [data-k=lands]"); g.click("#tabs [data-k=teams]"); say(g.locator(".stamp.pop").count()==0 and g.locator(".stamp").count()>=1,"анимация только один раз, отметка остаётся")
    # перенос
    g.click("#move summary"); code=g.input_value("#mvout"); g.locator("#move").scroll_into_view_if_needed(); shot(g,"move"); A=st(g); g.close()
    c=profile(); h=page(c,day=1); go(h); play(h,[1,2,1,2,1,2,1],[]); B=st(h); h.click("#alb2"); h.click("#move summary"); h.fill("#mvin",code[:-4]); h.click("#mvadd"); say("повреждён" in h.inner_text("#mvmsg") and st(h)["col"]==B["col"],h.inner_text("#mvmsg"))
    h.fill("#mvin",code); h.click("#mvadd"); M=st(h); say(set(M["col"])==set(A["col"])|set(B["col"]) and set(M["days"])=={"1","2"},h.inner_text("#mvmsg")); say(all(M["col"][q]["n"][d]==v for s in(A,B) for q in s["col"] for d,v in s["col"][q]["n"].items()),"счётчики обоих устройств целы")
    h.fill("#mvin",code); h.click("#mvadd"); say(st(h)["col"]==M["col"],"повтор: "+h.inner_text("#mvmsg")); back=h.input_value("#mvout"); h.click("#back"); say(h.is_visible("#end") and "Серия: 2 дня" in h.inner_text("#facts"),"серия после переноса: "+h.inner_text("#facts")); h.close()
    g=page(a); g.click("#alb"); g.click("#move summary"); g.fill("#mvin",back); g.click("#mvadd"); say(st(g)["col"]==M["col"],"обратно: на обоих устройствах одно и то же"); g.close()
    # сохранение без коллекции: уже названные открываются
    e=profile(); s={k:v for k,v in B.items() if k not in("col","dev")}; g=page(e); g.evaluate("([k,s])=>localStorage[k]=JSON.stringify(s)",[K,s]); g.reload(); g.wait_for_timeout(300); say(set(st(g)["col"])==set(B["col"]),"игроки из прошлых дней открыты: "+g.inner_text("#alb")); 
    # две вкладки
    g2=page(e); train(g); play(g,[2,0,0,0,0,0,0],[]); x=len(st(g)["col"]); train(g2); play(g2,[3,0,0,0,0,0,0],[]); say(len(st(g2)["col"])>=x and set(st(g)["col"])>=set(B["col"]),"вторая вкладка не затирает первую"); g.close(); g2.close()
    # хранилище закрыто
    z=profile(); g=page(z,CLOSED); say(g.locator("#start .nosave").is_visible(),"хранилище закрыто: "+g.locator("#start .nosave").inner_text()); shot(g,"closed"); go(g); play(g,[1,1,0,0,0,0,0],[]); say(g.inner_text("#gtext").startswith("+2 новых"),"игра и коллекция работают: "+g.inner_text("#gtext")); g.close()
    w=profile(1280); g=page(w); g.evaluate("([k,s])=>localStorage[k]=JSON.stringify(s)",[K,M]); g.reload(); g.wait_for_timeout(300); g.click("#alb"); g.locator("#groups .g",has_text="Vitality").first.click(); shot(g,"wide"); g.close()
    say(not err,f"ошибки: {err}"); print("готово",flush=True)
    sys.stdout.flush(); __import__('os')._exit(bool(bad))  # b.close() иногда зависает
sys.exit(bool(bad))
