"""Вид игры на 390 и 1280: снимки семи экранов, контраст всего видимого текста, заметность бойца через секунду после начала.
Запуск: python3 test/look.py [папка] [390|1280]"""
import io,json,pathlib,sys
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright as sp
from _ui import go,train,arch
R=pathlib.Path(__file__).resolve().parent.parent; OUT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp"); W=int(sys.argv[2]) if len(sys.argv)>2 else 390; bad=0
D=json.loads((R/"data/db.json").read_text())
def say(ok,t):
    global bad; bad+=not ok; print("да " if ok else "НЕТ",t,flush=True)
# текст и фон под ним; полупрозрачное складывается, под плашками сцены берётся худший случай: белое и чёрное
CON="""()=>{const P=s=>{const m=s.match(/[\\d.]+/g).map(Number);return[m[0],m[1],m[2],m[3]??1]},mix=(a,b)=>[0,1,2].map(i=>a[i]*a[3]+b[i]*(1-a[3])),l=v=>(v/=255)<=.04045?v/12.92:((v+.055)/1.055)**2.4,L=c=>.2126*l(c[0])+.7152*l(c[1])+.0722*l(c[2]),K=(a,b)=>{const x=L(a),y=L(b);return(Math.max(x,y)+.05)/(Math.min(x,y)+.05)},out=[];
 for(const e of document.querySelectorAll('body *')){if(!e.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})||e.closest('.s-dmg,.s-big,#x2,[disabled]'))continue;const own=[...e.childNodes].some(n=>n.nodeType===3&&n.data.trim())||e.matches('input,textarea');if(!own||/^(SCRIPT|STYLE)$/.test(e.tagName))continue;
  const s=getComputedStyle(e),fg=P(e.matches('text')?s.fill:s.color),st=[];let open=true;for(let q=e;q;q=q.parentElement){const b=P(getComputedStyle(q).backgroundColor);if(b[3])st.push(b);if(b[3]===1){open=false;break}if(q.id==='scene')break}
  const k=Math.min(...(open||st[st.length-1][3]<1?[[255,255,255],[0,0,0]]:[[0,0,0]]).map(z=>{let c=z;for(const b of st.slice().reverse())c=mix(b,c);return K(mix(fg,c),c)}));out.push([+k.toFixed(2),(e.id||e.className||e.tagName)+': '+(e.textContent||e.placeholder||'').trim().slice(0,24)])}
 return out.sort((a,b)=>a[0]-b[0])}"""
with sp() as p:
    b=p.chromium.launch(channel="chrome",args=["--use-angle=metal","--enable-gpu","--ignore-gpu-blocklist"]); m=W<600
    c=b.new_context(locale="ru-RU",viewport=dict(width=W,height=780 if m else 800),device_scale_factor=2 if m else 1,is_mobile=m,has_touch=m); g=c.new_page(); err=[]; g.on("pageerror",lambda e:err.append(str(e))); worst=[]; g.goto((R/"index.html").as_uri()); g.wait_for_timeout(900)
    def shot(n): g.screenshot(path=OUT/f"lk-{W}-{n}.png")
    def con(n): r=g.evaluate(CON); worst.append(r[0][0]); say(r[0][0]>=4.5,f"{n}: проверено надписей {len(r)}, самый низкий контраст {r[0][0]} ({r[0][1]})")
    shot("start"); con("старт"); go(g); used=[]
    # заметность: кадр с бойцом и без него, секунда после начала
    seen=[]
    for look in range(5):
        r=g.evaluate("""look=>{const a=ace3d,d=a.debug;a.pause(true);a.startRound({look});for(let i=0;i<20;i++)a.step(.05);a.render();const q=()=>document.getElementById('gl').toDataURL('image/png'),x=q(),f=d.squad.find(f=>f.root.visible);f.root.visible=false;a.render();const y=q();f.root.visible=true;return[x,y]}""",look)
        import base64
        A,B=[Image.open(io.BytesIO(base64.b64decode(u.split(",")[1]))).convert("RGB") for u in r]; A.thumbnail((700,900)); B=B.resize(A.size); mask=ImageChops.difference(A,B).convert("L").point(lambda v:255 if v>14 else 0); box=mask.getbbox()
        lin=lambda v:(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4); Y=lambda q:.2126*lin(q[0]/255)+.7152*lin(q[1]/255)+.0722*lin(q[2]/255); pa,pb,pm=A.load(),B.load(),mask.load(); ks=[]; edge=[]
        for y in range(box[1],box[3]):
            for x in range(box[0],box[2]):
                if pm[x,y]:
                    # экран на низкой яркости в светлой комнате: к картинке добавляется отражение
                    u,v=Y(pa[x,y])+.05,Y(pb[x,y])+.05; k=max(u,v)/min(u,v); ks.append(k)
        ks.sort(); share=sum(k>=1.5 for k in ks)/len(ks); seen.append((share,ks[len(ks)//2],(box[3]-box[1])/A.size[1]))
        if look==0:
            dim=A.point([int(255*((v/255)**2.2*.3)**(1/2.2)) for v in range(256)]*3); dim.save(OUT/f"lk-{W}-dim.png")
    say(min(s[0] for s in seen)>=.6,"боец через 1 с отличается по яркости от фона (от 1,5:1): "+", ".join(f"{s[0]:.0%} силуэта, медиана {s[1]:.1f}:1, рост {s[2]:.0%} экрана" for s in seen))
    g.evaluate("ace3d.pause(false)"); g.reload(); g.wait_for_timeout(1300); shot("round"); con("раунд")
    for n,k in enumerate((2,3,1,0,3,2,1)):
        g.wait_for_selector("#game:not([hidden])",timeout=9000); q=next(x for x in D["prompts"] if x["t"]["ru"]==g.inner_text("#task"))
        if n==2: g.fill("#ans","qwertyzz"); g.keyboard.press("Enter"); g.wait_for_timeout(700); con("ошибка")
        if n==3: g.click("#dbl")
        if k: i=next(i for i,z in q["a"] if z==k and D["players"][i]["n"] not in used); used.append(D["players"][i]["n"]); g.fill("#ans",used[-1]); g.keyboard.press("Enter")
        else: g.click("#pass")
        if n==0: g.wait_for_timeout(1150); shot("head")
        if n==1: g.wait_for_timeout(2150); shot("ace"); con("эйс")
        g.wait_for_selector("#rev:not([hidden])",timeout=9000); g.wait_for_timeout(200)
        if n==0: con("результат раунда")
        g.keyboard.press("Enter")
        if n==5: g.wait_for_timeout(200); g.keyboard.press("Enter")
    g.wait_for_selector("#end:not([hidden])"); g.wait_for_timeout(500); shot("end"); con("итог"); g.evaluate("scrollBy(0,520)"); g.wait_for_timeout(150); shot("end2"); g.click("#vs"); con("имя"); g.click("#pic"); g.wait_for_selector("#card:not([hidden])"); g.wait_for_timeout(300); g.locator("#cimg").screenshot(path=OUT/f"lk-{W}-pic.png")
    g.click("#alb2"); g.locator("#groups .g").nth(0).click(); g.wait_for_timeout(300); shot("col"); con("коллекция"); g.evaluate("scrollTo(0,0)"); g.click("#move summary"); con("перенос"); say(g.evaluate("document.documentElement.scrollWidth<=innerWidth"),"не шире экрана")
    say(not err,f"ошибки: {err}"); print("самый низкий контраст:",min(worst)); c.close()
    sys.stdout.flush(); __import__('os')._exit(bool(bad))  # b.close() иногда зависает
sys.exit(bool(bad))
