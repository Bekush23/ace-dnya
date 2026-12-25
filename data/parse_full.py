"""Сборка players_full.json из кэша data/raw (Liquipedia, CC BY-SA 3.0). Сеть не используется.
Игрок = страница (pageid). Команды берём из истории на странице, турниры из составов.
Игра начинается с CS:GO: всё до CUT, а также 1.6 и Source, в базу не попадает."""
import collections,json,re,sys
import lp_api
from load_full import load
from wikitext import clean,templates
def offline(*a): sys.exit("страницы нет в кэше: сначала запусти load_full.py")
lp_api._open=offline
TODAY="2026-12-25"
CUT="2012-08-21"                                         # выход CS:GO
STAFF=re.compile(r"coach|manag|stream|content|\borg|analy|cast|talent|broadcast|owner|founder|ceo|staff|observer|director|ambassador|president|host|scout|head of|^gm$|data sci|psych",re.I)
key=lambda s:(lambda t:t[:1].upper()+t[1:])(re.sub(r"[_\s]+"," ",s.split("#")[0]).strip())
low=lambda s:re.sub(r"[_\s]+"," ",s).strip().lower()
T,P=load()
from load_missing import missing
for i,p in missing().items():                      # нет в Category:Players, но есть в составах турниров
    if i not in P and templates(clean(p["text"]),"Infobox player"): P[i]=p
TITLE={}
for i,p in P.items():
    for r in p["redirects"]: TITLE.setdefault(key(r),i)
for i,p in P.items(): TITLE[key(p["title"])]=i
warn=collections.defaultdict(list)
def bounds(s):
    """'2008-??-??' -> ('2008-01-01','2008-12-31'); 'Present' -> сегодня"""
    s=s.strip(" '\t\n")
    if re.search("present",s,re.I): return TODAY,TODAY
    m=re.match(r"([\d?]{4})(?:-([\d?]{1,2}))?(?:-([\d?]{1,2}))?",s)
    if not m: return None
    y,mo,d=m[1],m[2] or "??",m[3] or "??"
    f=lambda v,a,b:(v.replace("?",a) ,v.replace("?",b))
    if y.startswith("??"): return None
    lo,hi=f(y,"0","9"); M=("01","12") if "?" in mo else (mo.zfill(2),)*2; D=("01","31") if "?" in d else (d.zfill(2),)*2
    return f"{lo}-{M[0]}-{D[0]}",min(TODAY,f"{hi}-{M[1]}-{D[1]}")
def sections(raw):
    """[(игра по заголовку или None, кусок истории)]"""
    out=[]; g=None; at=0
    for m in re.finditer(r"'{2,5}\s*((?:Count\w*[- ]?Strike|Organi[sz]ation|Broadcasting|Management)[^'\n{}]*)'{2,5}",raw,re.I):
        out.append((g,raw[at:m.start()])); at=m.end(); h=m[1].lower()
        g="go" if re.search(r"global|of ?fensive|strike:? ?2",h) else "css" if "source" in h else "other" if "online" in h or not h.startswith("count") else "cs1"
    return out+[(g,raw[at:])]
def history(raw): return [dict(x,g=g) for g,part in sections(raw) for x in periods(part)]
def periods(raw):
    out=[]
    for pos,kw in templates(raw,"TH"):
        if len(pos)<2: warn["TH"].append(pos); continue
        a=re.split(r"\s*[—–]\s*|\s+-\s+",pos[0],maxsplit=1); b=[bounds(x) for x in a]
        team=re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]",r"\1",pos[1]).strip(" '"); st=" ".join(pos[2:]).strip()
        if len(b)<2 or not b[0] and not b[1]: b=None
        else: b=[b[0] or b[1],b[1] or b[0]]
        out.append(dict(t=team,f=b[0][0] if b else "",to=b[1][1] if b else "",x=int(bool(b) and "?" in pos[0]),s=st,link=kw.get("link","")))
    return out
split=lambda s:[x.strip() for x in re.split(r"[,;]|<br\s*/?>|\s/\s",re.sub(r"<ref.*?(/>|</ref>)|'''?","",s,flags=re.S)) if x.strip()]
ROLE={"awp":"awp","awper":"awp","igl":"igl","in-game leader":"igl","rifle":"rifle","rifler":"rifle","entry":"entry","entryfragger":"entry","support":"support","lurk":"lurk","lurker":"lurk"}
GAME={"csgo":("2012-08-01","2023-09-27"),"cs2":("2023-09-27",TODAY)}
O={}; games_seen=collections.Counter(); statuses=collections.Counter()
for i,p in P.items():
    kw=templates(clean(p["text"]),"Infobox player")[0][1]
    h=history(kw.get("team_history","")); games_seen.update(re.findall(r"'{2,5}([^'\n{}]{3,60})'{2,5}\s*(?:<br\s*/?>)?\s*(?=\n|\{\{TH)",kw.get("team_history","")))
    statuses.update(x["s"].lower() for x in h)
    play=[x for x in h if not STAFF.search(x["s"]) or re.search(r"player",x["s"],re.I)]
    O[i]=dict(id=i,page=p["title"],nick=kw["id"],alt=split(kw.get("ids",""))+split(kw.get("nicknames","")),countries=[kw[c] for c in("country","country2") if kw.get(c)],
        roles=sorted({ROLE[r.lower()] for r in split(kw.get("roles","")+","+kw.get("role","")) if r.lower() in ROLE}),status=kw.get("status","").strip().title(),
        games=[g for g,(a,b) in GAME.items() if re.match("y|t|1",kw.get(g,""),re.I) and any(x["f"] and x["f"]<=b and x["to"]>=a for x in play)],
        flags={g for g in("cs1","css","csgo","cs2") if re.match("y|t|1",kw.get(g,""),re.I)},play=play,teams=[{k:v for k,v in x.items() if v not in("",0,None)} for x in play],staff=[x for x in h if x not in play],stier=[],majors=[])
# --- турниры
flagc=collections.defaultdict(collections.Counter); raw=[]
SKIP=re.compile(r"Leaderboard|Frequent Flyers|Circuit|Cup Ranking|Grand Slam|Match of LeGGends",re.I); titles={p["title"] for p in T.values()}
def persons(s):
    """[(команда, [(ник, ссылка, флаг)])]: TeamCard до 2025 и TeamParticipants с 2025/26"""
    out=[]
    for pos,kw in templates(s,"TeamCard"):
        r=[]
        for k,v in kw.items():
            m=re.fullmatch(r"([ps]\d+)",k)
            if m and v and not re.search("coach",kw.get(k+"pos","")+kw.get(k+"role",""),re.I): r.append((v,kw.get(k+"link",""),kw.get(k+"flag","")))
        out.append((kw.get("team",""),r))
    for pos,kw in templates(s,"TeamParticipants"):
        for b in pos:
            for q,k2 in templates(b,"Opponent"):
                r=[(a[0],k.get("link",""),k.get("flag","")) for a,k in templates(k2.get("players",""),"Person") if a and not STAFF.search(k.get("role","")+k.get("type",""))]
                out.append((q[0] if q else "",r))
    return [(re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]",r"\1",t).strip(),r) for t,r in out if t]
def side(m,n):
    """карты, выигранные сторонами в матче финала"""
    w=[0,0]
    for k in range(1,8):
        for pos,kw in templates(m.get(f"map{k}",""),"Map"):
            if kw.get("finished","").lower() in("skip","","false"): continue
            if kw.get("winner") in("1","2"): w[int(kw["winner"])-1]+=1; continue
            s=[sum(int(v) for q,v in kw.items() if re.fullmatch(rf"(o\d+)?t{z}(t|ct)",q) and v.isdigit()) for z in(1,2)]
            if s[0]!=s[1]: w[s[1]>s[0]]+=1
    return w
def champion(s):
    """(сокращение победителя, финалиста) или None, если не читается однозначно"""
    r={}
    for pos,kw in templates(s,"prize pool slot"):
        if kw.get("place") in("1","2") and pos:
            t=[x for x in pos if x.strip()]
            if len(t)==1: r[kw["place"]]=t[0]
    if "1" in r: return r["1"],r.get("2","")
    br=templates(s,"Bracket")
    if not br: return None
    kw=br[-1][1]; rounds=[(int(m[1]),k) for k in kw for m in [re.fullmatch(r"R(\d+)M(\d+)",k)] if m and m[2]=="1"]
    if not rounds: return None
    n=max(rounds)[0]
    if f"R{n}M2" in kw and "TP" not in kw: return None
    mt=templates(kw[f"R{n}M1"],"Match")
    if not mt: return None
    m=mt[0][1]; op=[(templates(m.get(f"opponent{z}",""),r"\w*Opponent") or [([""],{})])[0] for z in(1,2)]
    n_=[(a[0] if a else "") for a,_ in op]
    if not all(n_): return None
    w=side(m,2)
    if m.get("winner") in("1","2"): w=[2,0] if m["winner"]=="1" else [0,2]
    elif w[0]==w[1]:
        sc=[k.get("score","") for _,k in op]
        if sc[0].isdigit() and sc[1].isdigit(): w=[int(x) for x in sc]
    if w[0]==w[1] or max(w)<1: return None
    return (n_[0],n_[1]) if w[0]>w[1] else (n_[1],n_[0])
sq=lambda s:re.sub(r"[^a-z0-9]","",s.lower())
SHORT={"fnc":"fnatic","fx":"fragexecutors","mouz":"mousesports","tsm":"teamsolomid","vg":"verygames","pgs":"teampentagram","astana":"astanadragons","ss":"spaceso","vitality":"teamvitality","liquid":"teamliquid","nip":"ninjasinpyjamas","vp":"virtuspro","navi":"natusvincere","mym":"meetyourmakers","sk":"skgaming","col":"complexity","vit":"teamvitality","eg":"evilgeniuses","c9":"cloud9","tl":"teamliquid","ibp":"ibuypower","3d":"team3d","lgb":"lgbesports","mtw":"mtw","wnv":"wnvteamwork","nv":"teamenvyus","envyus":"teamenvyus","ldlc":"teamldlccom","verygames":"teamverygames","lg":"luminositygaming"}
def which(sh,cards):
    """сокращение -> номер карточки; только при единственном совпадении"""
    a=sq(sh.split("|")[0]); a2=SHORT.get(a,a)
    for f in(lambda t:t in(a,a2),lambda t:t in("team"+a,a+"esports",a+"gaming",a+"team",a+"clan","team"+a2),lambda t:len(a)>2 and (a in t or a2 in t or t in a and len(t)>2)):
        c=[k for k,(t,_) in enumerate(cards) if f(sq(t))]
        if len(c)==1: return c[0]
    c=[k for k,(t,_) in enumerate(cards) if "".join(w[0] for w in re.findall(r"[A-Za-z0-9]+",t)).lower()==a]
    return c[0] if len(c)==1 else None
E_=[]
for tid,p in T.items():
    s=clean(p["text"]); ib=templates(s,"Infobox league")
    if not ib or SKIP.search(p["title"]): continue
    kw=ib[0][1]; d=re.match(r"\d{4}-\d\d-\d\d",kw.get("edate","") or kw.get("sdate","") or kw.get("date","")); e=d[0] if d else ""
    if not e: warn["нет даты"].append(p["title"]); continue
    if e>TODAY or e<CUT or kw.get("game","").lower() not in("csgo","cs2"): continue
    cards=persons(s)
    if not cards: warn["нет составов"].append(p["title"]); continue
    base=re.sub(r"/[^/]+$","",p["title"]); stage=not p["title"].endswith("/Finals") and (p["title"]+"/Finals" in titles or base+"/Finals" in titles)
    ch=champion(s)
    if ch and ch[0].lower()=="tbd": warn["отменён"].append(p["title"]); continue
    if stage: ch=None
    w=[which(x,cards) if x else None for x in ch] if ch else [None,None]
    E_.append(dict(e=p["title"],n=kw.get("name") or p["title"],d=e,cards=cards,w=w,ch=ch,stage=stage))
for ev in E_:
    for t,r in ev["cards"]:
        for n,l,f in r:
            i=TITLE.get(key(l or n))
            if i and f: flagc[f.lower()][O[i]["countries"][0]]+=1
FL={f:c.most_common(1)[0][0] for f,c in flagc.items() if c.most_common(1)[0][1]>=.6*sum(c.values())}
unres=collections.Counter(); n_ok=0
REN={"nip":"ninjas in pyjamas","outsiders":"virtus.pro","bb":"betboom","pvision":"parivision","100t":"100 thieves","the one":"1win","cph flames":"copenhagen flames","chaos ec":"chaos","ex-chaos ec":"chaos"}   # те же команды под другим именем
tk=lambda t:(lambda k:REN.get(k,k))(re.sub(r"^team | (esports|gaming|clan|team)$","",re.sub(r"<[^>]+>|\(.*?\)","",low(t)).strip()))
def mix(ev,t,r):
    """состав шоу-матча (Team 27015, BLAST Dream Team): с 2013 года ни у одного участника такой команды нет в истории. Сборные стран на WESG и чемпионате мира - настоящие команды"""
    if ev["d"]<"2013" or re.search("World Electronic Sports Games|World Championships",ev["e"]): return False
    known=[O[i] for n,l,f in r for i in [TITLE.get(key(l or n))] if i and O[i]["teams"]]
    k=tk(t); return bool(known) and not any(k in tk(x["t"]) or tk(x["t"]) in k for o in known for x in o["teams"])
for ev in E_:
    for k,(t,r) in enumerate(ev["cards"]):
        if mix(ev,t,r): warn["шоу-состав"].append((ev["e"],t)); continue
        for n,l,f in r:
            i=TITLE.get(key(l or n)); o=O.get(i)
            if o:
                y=int(ev["d"][:4]); ys=[int(z[:4]) for x in o["teams"] for z in(x.get("f"),x.get("to")) if z]
                bad=f.lower() in FL and FL[f.lower()] not in o["countries"] and len(o["countries"])<2
                if ys and not min(ys)-1<=y<=max(ys)+1 or bad: o=None; warn["чужая страница"].append((ev["e"],n,f))
            if not o: unres[n]+=1; continue
            n_ok+=1; z={"e":ev["e"],"d":ev["d"],"t":t}
            if ev["w"][0]==k: z["pl"]="1"
            elif ev["w"][1]==k: z["pl"]="2"
            if not any(x["e"]==ev["e"] and x["t"]==t for x in o["stier"]): o["stier"].append(z)
# --- мейджоры из проверенной базы (вместе с ручными местами Сингапура)
CZ=lambda c:{"Czechia":"Czech Republic"}.get(c,c)
lost=[]
for m in json.load(open("players_raw.json")):
    c=[TITLE.get(key(m["link"] or m["nick"]))]
    if not c[0] or (CZ(m["country"]) not in O[c[0]]["countries"]): c=[i for i,o in O.items() if low(o["nick"])==low(m["nick"]) and CZ(m["country"]) in o["countries"]]
    if len(c)!=1 or O[c[0]]["majors"]: lost.append((m["nick"],m["link"],m["country"],len(c))); continue
    O[c[0]]["majors"]=m["ev"]; O[c[0]]["mkey"]=[m["nick"],m["link"],m["flag"]]
# --- только CS:GO и CS2
def keep(o):
    """периоды игрока в CS:GO/CS2. Не ясно, какая игра, - период не берём"""
    seen={tk(e["t"]) for e in o["stier"]+o["majors"]}; go=o["flags"]&{"csgo","cs2"}; old=o["flags"]&{"cs1","css"}; out=[]
    for x in o["play"]:
        if x["g"] in("cs1","css","other") and not(x["to"]>=CUT and tk(x["t"]) in seen) or x["to"] and x["to"]<CUT: continue
        proof=x["g"]=="go" or tk(x["t"]) in seen or go and (not old or x["f"]>="2013-07-01")
        if not x["to"] and not proof: continue
        if not proof: drop["период: игра не ясна"]+=1; continue
        y={k:v for k,v in x.items() if v not in("",0,None) and k!="g"}
        if y.get("f","9")<CUT: y["f"]=CUT
        out.append(y)
    return out
drop=collections.Counter(); full=[]; unclear=[]
for o in O.values():
    o["teams"]=keep(o); go=o["flags"]&{"csgo","cs2"}
    if o["teams"] or o["stier"] or o["majors"]: full.append(o); continue
    last=max((x["to"] for x in o["play"]),default="")
    if not go: drop["игрок: только 1.6/Source"]+=1; continue
    st=[x for x in o["staff"] if x["to"]>=CUT]
    unclear.append(dict(nick=o["nick"],page=o["page"],countries=o["countries"],last=last,why="в CS:GO записан только в штабе" if st else "нет истории команд" if not o["play"] else "отметка CS:GO есть, но все команды до 21.08.2012" if last<CUT else "период на границе, игра не указана",
        teams=[f'{x["t"]} {x["f"]}..{x["to"]} {x["s"]}'.strip() for x in (o["play"]+st)[-3:]]))
for o in full:
    ys=[int(z[:4]) for x in o["teams"] for z in(x.get("f"),x.get("to")) if z]+[int(x["d"][:4]) for x in o["stier"]+o["majors"]]; o["years"]=[min(ys),max(ys)] if ys else []
    o["games"]=sorted(o["games"]); [o.pop(k) for k in("flags","play","staff")]
if __name__=="__main__":
    json.dump(dict(players=full,events=[dict(e=e["e"],n=e["n"],d=e["d"],win=e["cards"][e["w"][0]][0] if e["w"][0] is not None else None,final=e["cards"][e["w"][1]][0] if e["w"][1] is not None else None) for e in E_]),open("players_full.json","w"),ensure_ascii=False,separators=(",",":"))
    json.dump(unclear,open("unclear_csgo.json","w"),ensure_ascii=False,indent=1)
    print("игроков",len(full),"из",len(O),dict(drop),"неясных",len(unclear),collections.Counter(u["why"] for u in unclear)); print("турниров",len(E_),"с победителем",sum(e["w"][0] is not None for e in E_),"этапы лиг",sum(e["stage"] for e in E_))
    print("победитель не прочитан:",[(e["e"],e["ch"],[c[0] for c in e["cards"]][:4]) for e in E_ if e["w"][0] is None and not e["stage"]])
    print("мест в составах: привязано",n_ok,"нет страницы",sum(unres.values()),unres.most_common(20)); print("мейджоры не привязаны",len(lost),lost)
    for k,v in warn.items(): print(k,len(v),v[:12])
    print("заголовки в истории",games_seen.most_common(40)); print("статусы",[x for x in statuses.most_common(120) if x[0] and not STAFF.search(x[0])])
