"""Картинки для ссылок 1200x630: og.jpg и en/og.jpg. Двор и боец из игры, сверху название и подзаголовок.
Запуск после build.py: python3 tools/og.py"""
import json,pathlib,os,sys
from playwright.sync_api import sync_playwright as sp
R=pathlib.Path(__file__).resolve().parent.parent
JS="""async([name,lead])=>{const g=document.createElement('canvas').getContext('2d'),w=1200,h=630,F='"Golos Text",sans-serif',SP='"Rubik Spray Paint",'+F;g.canvas.width=w;g.canvas.height=h;
 await Promise.all([document.fonts.load('80px "Rubik Spray Paint"',name),document.fonts.load('600 40px "Golos Text"',lead)]);
 const a=ace3d;a.pause(true);a.startRound({look:1});a.setTime(1);for(let i=0;i<36;i++)a.step(.05);a.resize(w,h,{x:330,y:0,w:870,h});a.render();g.drawImage(document.getElementById('gl'),0,0,w,h);
 const words0=name.length>10?2:1,s=g.createLinearGradient(0,0,760,0);s.addColorStop(0,THEME.night);s.addColorStop(.62,THEME.css.plate);s.addColorStop(1,THEME.night+'00');g.fillStyle=s;g.fillRect(0,0,760,h);
 let z=words0>1?122:150;const words=words0>1?name.split(/ (?=the )/):[name];do g.font=(z-=2)+'px '+SP;while(Math.max(...words.map(x=>g.measureText(x).width))>560);g.fillStyle=THEME.main;let y=70+z*.8;for(const x of words){g.fillText(x,56,y);y+=z*1.05}
 g.font='600 38px '+F;g.fillStyle=THEME.text;let line='';y+=4;for(const x of lead.split(' ')){if(line&&g.measureText(line+' '+x).width>470){g.fillText(line,60,y);y+=50;line=x}else line+=(line?' ':'')+x}g.fillText(line,60,y);
 ['hit','head','ace'].forEach((k,i)=>{const X=60+i*116;g.fillStyle=THEME.css[k];g.beginPath();g.roundRect(X,520,100,56,6);g.fill();g.fillStyle=THEME.night;g.font='800 32px '+F;g.textAlign='center';g.fillText(['+10','+25','+50'][i],X+50,560);g.textAlign='left'});
 return g.canvas.toDataURL('image/jpeg',.88)}"""
with sp() as p:
    b=p.chromium.launch(channel="chrome",args=["--use-angle=metal","--enable-gpu","--ignore-gpu-blocklist"])
    for l,f in(("ru","og.jpg"),("en","en/og.jpg")):
        T=json.loads((R/f"src/i18n/{l}.json").read_text()); g=b.new_page(locale=l,viewport=dict(width=1200,height=800)); g.goto((R/"index.html").as_uri()); g.wait_for_timeout(1500)
        import base64; d=base64.b64decode(g.evaluate(JS,[T["title"],T["pic.lead"]]).split(",")[1]); (R/f).write_bytes(d); print(f,len(d))
    sys.stdout.flush(); os._exit(0)
