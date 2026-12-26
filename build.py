"""Сборка: index.html (русская страница) и en/index.html (английская). Код и база в них одинаковые, разные только тексты до запуска скрипта.
Картинки для ссылок делает tools/og.py: og.jpg и en/og.jpg."""
import base64,html,json,pathlib,re
r=pathlib.Path(__file__).parent
SITE="https://bekush23.github.io/ace-dnya/"   # адрес после публикации. От него зависят hreflang, canonical и картинка для ссылок
URL={"ru":SITE,"en":SITE+"en/"}
parts={"/*THEME*/":"src/theme.js","/*RU*/":"src/i18n/ru.json","/*EN*/":"src/i18n/en.json","/*I18N*/":"src/i18n.js","/*CSS3D*/":"src/scene3d.css","/*CORE*/":"src/core.js","/*SAVE*/":"src/save.js","/*DUEL*/":"src/duel.js","/*ALBUM*/":"src/album.js","/*SMOKE*/":"src/smoke.js","/*STATS*/":"src/stats.js","/*STATSUI*/":"src/stats-ui.js","/*PICK*/":"src/picker.js","/*SMOKEUI*/":"src/smoke-ui.js","/*TRANS*/":"src/transfers.js","/*TRANSUI*/":"src/transfers-ui.js","/*TDB*/":"data/transfers.json","/*XDB*/":"data/smoke.json","/*THREE*/":"vendor/three.min.js","/*SCENE3D*/":"src/scene3d.js","/*SOUND*/":"src/sound.js","/*DB*/":"data/db.json","/*OLD*/":"data/legacy.json"}
src=(r/"src/index.src.html").read_text()
e=lambda s:html.escape(s,quote=True)
hue=lambda n:re.search(rf"\b{n} = '(#\w+)'",(r/"src/theme.js").read_text())[1]   # цвета значка тоже из палитры
ICON="data:image/svg+xml;base64,"+base64.b64encode(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="{hue("night")}"/><path d="M16 4v8M16 20v8M4 16h8M20 16h8" stroke="{hue("main")}" stroke-width="4"/><circle cx="16" cy="16" r="2" fill="{hue("main")}"/></svg>'.encode()).decode()
def head(l,t):
    m=lambda k,v,a="property":f'<meta {a}="{k}" content="{e(v)}">'
    return "\n".join([m("description",t["meta.desc"],"name"),m("claude:search",t["meta.search"],"name"),f'<link rel="icon" href="{ICON}">',f'<link rel="canonical" href="{URL[l]}">',
      *(f'<link rel="alternate" hreflang="{k}" href="{u}">' for k,u in [*URL.items(),("x-default",URL["en"])]),
      m("og:type","website"),m("og:site_name",t["title"]),m("og:title",t["title"]),m("og:description",t["meta.desc"]),m("og:url",URL[l]),m("og:locale",{"ru":"ru_RU","en":"en_US"}[l]),
      m("og:image",URL[l]+"og.jpg"),m("og:image:width","1200"),m("og:image:height","630"),m("twitter:card","summary_large_image","name")])
# ответы заданий занимают треть базы: на странице это строки, разбирает их unpackAnswers в src/core.js
PACK=[chr(i) for i in range(40,127) if chr(i) not in "<\\"]
def pack(f,x):
    if f.endswith("db.json"):
        for p in x["prompts"]: assert all(i<85*85 and 0<t<4 for i,t in p["a"]); p["a"]=" ".join("".join(PACK[i//85]+PACK[i%85] for i,t in p["a"] if t==k) for k in (1,2,3))
        x["players"]=[[p["id"],p["n"]]+([q] if (q:={k:v for k,v in p.items() if k not in("id","n")}) else []) for p in x["players"]]   # разбирает unpackPlayer
    return x
# карточки главного меню: третий режим - это строка в src/modes.json, тексты в src/i18n и запись в MODES (src/index.src.html)
def modes():
    return "\n".join(f'''  <article class="mode" id="mode-{m["id"]}"><h2 data-t="{m["name"]}"></h2><p class="lead" data-t="{m["lead"]}"></p><p class="st" id="st-{m["id"]}"></p><button class="go" id="play{m["sfx"]}" data-t="play"></button></article>''' for m in MODES)
# тренировка и архив лежат внутри экрана режима, кнопки после партии одинаковы у всех
MODES=json.loads((r/"src/modes.json").read_text())
def tools(m): return f'''<div class="tools" id="tools-{m["id"]}"><div class="row"><button class="quiet" id="train{m["sfx"]}" type="button" data-t="train"></button><button class="quiet" id="arch-{m["id"]}" type="button" aria-expanded="false" aria-controls="week-{m["id"]}" data-t="arch"></button></div><div class="week" id="week-{m["id"]}" hidden></div></div>'''
AFTER='''<div class="row after"><button class="big go nxt" type="button"></button><button class="big quiet tomenu" type="button" data-t="tomenu"></button></div>'''
src=src.replace("<!--MODES-->",modes()).replace("<!--AFTER-->",AFTER).replace("<!--BOTTOM-->",'<button class="big quiet tomenu low" type="button" data-t="tomenu"></button>')
for m in MODES: assert src.count(f"<!--TOOLS:{m['id']}-->")==1; src=src.replace(f"<!--TOOLS:{m['id']}-->",tools(m))
for l in URL:
    t=json.loads((r/f"src/i18n/{l}.json").read_text()); s=src.replace("{{lang}}",l).replace("<!--HEAD-->",head(l,t))
    s=re.sub(r'(<[^<>]*\sdata-t="([\w.]+)"[^<>]*>)(?=</)',lambda m:m[1]+e(t[m[2]]),s)   # тексты видны до запуска скрипта и поисковикам
    s=re.sub(r'\sdata-l="([^"]+)"',lambda m:m[0]+"".join(f' {a}="{e(t[k])}"' for a,k in (x.split(":") for x in m[1].split(";"))),s)
    for k,f in parts.items():
        assert s.count(k)==1,k
        x=(r/f).read_text(); s=s.replace(k,json.dumps(pack(f,json.loads(x)),ensure_ascii=False,separators=(",",":")).replace("</","<\\/") if f.endswith("json") else x.replace("</script","<\\/script"))
    s=re.sub(r"FONT:([\w-]+)",lambda m:"data:font/woff2;base64,"+base64.b64encode((r/"vendor/fonts"/(m[1]+".woff2")).read_bytes()).decode(),s)  # шрифты внутри файла
    out=r/("index.html" if l=="ru" else f"{l}/index.html"); out.parent.mkdir(exist_ok=True); out.write_text(s); print(out.relative_to(r),len(s.encode()))
