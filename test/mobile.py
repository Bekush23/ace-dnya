"""Раунд при открытой клавиатуре: задание, таймер, поле, кнопки, сообщение и голова бойца видны для каждого задания базы.
android: клавиатура сжимает страницу; ios: страница прежняя, меньше только visualViewport.
Запуск: python3 test/mobile.py [папка для скриншотов] [android, ios или ios-390x410] [ru или en]"""
import json,pathlib,sys
from playwright.sync_api import sync_playwright as sp
from _ui import go,train,arch
R=pathlib.Path(__file__).resolve().parent.parent; OUT=sys.argv[1] if len(sys.argv)>1 else None
LANG=sys.argv[3] if len(sys.argv)>3 else "ru"; MSG=json.loads((R/f"src/i18n/{LANG}.json").read_text())["e.unsure"]
T=[p["t"][LANG] for p in json.loads((R/"data/db.json").read_text())["prompts"]]
ONLY=sys.argv[2] if len(sys.argv)>2 else ""
CASES=[("android",360,310),("android",360,400),("android",390,390),("ios",360,310),("ios",390,390),("ios",390,410)]
FAKE="Object.defineProperty(visualViewport,'height',{get:()=>window.__kb||innerHeight})"
FREEZE="const o=setTimeout;window.setTimeout=(f,t,...a)=>t>2e4&&t<=25e3?0:o(f,t,...a)"  # раунд не кончается, пока идёт проверка
CHECK="""async([texts,h,msg])=>{const $=i=>document.getElementById(i),bad=[];let low=0;const tick=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
 for(const t of texts){$('task').textContent=t;$('msg').textContent=msg;await tick();
  const r=i=>$(i).getBoundingClientRect(),plate=document.querySelector('main .wrap').getBoundingClientRect(),v=(f=>f.world('head').project(ace3d.debug.cam))(ace3d.debug.squad.find(f=>f.root.visible)),sc=r('scene'),head={x:sc.left+(v.x+1)/2*sc.width,y:sc.top+(1-v.y)/2*sc.height},top=r('rounds').bottom;low=Math.max(low,plate.height);
  const e={экран:['sec','rounds','task','ans','pass','dbl','msg'].every(i=>r(i).top>=-1&&r(i).bottom<=h+1&&r(i).left>=0&&r(i).right<=innerWidth),верх:top<=plate.top&&r('sec').bottom<=r('rounds').top+1,сообщение:r('msg').bottom<=plate.top&&r('msg').top>=top,голова:head.y-8>=top&&head.y+8<=r('msg').top&&head.x>0&&head.x<innerWidth,ширина:document.documentElement.scrollWidth<=innerWidth};
  const no=Object.keys(e).filter(k=>!e[k]);if(no.length)bad.push([t,no,Math.round(top),Math.round(head.y),Math.round(r('msg').top),Math.round(plate.top)])}
 return {bad,low}}"""
fail=0
with sp() as p:
    b=p.chromium.launch(channel="chrome",args=["--use-angle=metal","--enable-gpu","--ignore-gpu-blocklist"])
    for kind,w,h in CASES:
        if ONLY not in f"{kind}-{w}x{h}": continue
        c=b.new_context(locale=LANG,viewport=dict(width=w,height=h if kind=="android" else 664),device_scale_factor=2,has_touch=True,is_mobile=True); g=c.new_page(); g.on("pageerror",lambda e:print("ОШИБКА",e))
        g.add_init_script(FREEZE)
        if kind=="ios": g.add_init_script(FAKE)
        g.goto((R/"index.html").as_uri(),wait_until="domcontentloaded"); g.wait_for_timeout(500); go(g); g.evaluate("document.fonts.ready")
        if kind=="ios": g.evaluate("h=>{window.__kb=h;visualViewport.dispatchEvent(new Event('resize'))}",h)
        g.wait_for_timeout(1000)
        if OUT: g.screenshot(path=f"{OUT}/kb-{LANG}-{kind}-{w}x{h}.png",clip=dict(x=0,y=0,width=w,height=h))
        # боец выглядывает только часть времени, поэтому задания проверяются порциями в начале раунда
        bad=[]; low=0
        for k in range(0,len(T),25):
            g.evaluate("ace3d.startRound({look:0})"); g.wait_for_timeout(600); r=g.evaluate(CHECK,[T[k:k+25],h,MSG]); bad+=r["bad"]; low=max(low,r["low"])
        fail+=len(bad); print(LANG,kind,f"{w}x{h}",f"не помещается: {len(bad)} из {len(T)}, самая высокая плашка {low:.0f} px",bad[:2]); c.close()
    sys.stdout.flush(); __import__('os')._exit(bool(fail))  # b.close() иногда зависает
sys.exit(bool(fail))
