"""Сборка базы заданий (Liquipedia, CC BY-SA 3.0).
Мейджоры: players_raw.json (проверенная база). Карьера, S-tier, роли: players_full.json,
там уже только CS:GO и CS2, с 21.08.2012."""
import json,re,collections
from lp import get
from templates import make,land,team,same,both
P=json.load(open("players_raw.json"))
# Сингапур 2026: места в базе Liquipedia ещё не проставлены. Победитель FURIA, финалист NAVI (dotesports, keengamer, gaming.net)
SG="PGL/2026/Singapore"; SGP={"furia":"1","natus vincere":"2","g2":"3-4","the one":"3-4"}
for p in P:
    for e in p["ev"]:
        if e["e"]==SG and e["t"] in SGP: e["pl"]=SGP[e["t"]]
stats=get(["Majors","Majors/Player Statistics","Majors/Player Database","Majors/Team Statistics","Template:Majors Navbox"])["pages"]["Majors/Player Statistics"]
low=lambda s:s.lower().replace("dev1ce","device")
# --- полная база: сначала 665 участников мейджоров в прежнем порядке, затем остальные
FD=json.load(open("players_full.json")); EV={e["e"]:e for e in FD["events"]}
mk={tuple(p["mkey"]):p for p in FD["players"] if p.get("mkey")}
for p in P: p["full"]=mk[(p["nick"],p["link"],p["flag"])]
old_ids={p["full"]["id"] for p in P}
P+=[dict(nick=p["nick"],link=p["page"],flag="",country=p["countries"][0],ev=[],full=p) for p in sorted(FD["players"],key=lambda p:p["id"]) if p["id"] not in old_ids]
def canon(t):
    t=re.sub(r"<[^>]+>|\(counter-strike[ _]team\)","",t.lower().replace("_"," ")).strip(); return CAN.get(t,t)
SAME={"NAVI":["natus vincere"],"G2":["g2 esports","g2"],"Ninjas in Pyjamas":["ninjas in pyjamas","nip"],"fnatic":["fnatic"],"Team Liquid":["team liquid","liquid"],"FaZe":["faze clan","faze"],"Virtus.pro (или Outsiders)":["virtus.pro","outsiders"],"Cloud9":["cloud9"],"Astralis":["astralis"],"Vitality":["team vitality","vitality"],"FURIA":["furia","furia esports"],"Team Spirit":["team spirit","spirit"],"MOUZ (или mousesports)":["mouz","mousesports"],"Complexity":["complexity","complexity gaming","los angeles complexity"],"HellRaisers":["hellraisers"],"Heroic":["heroic"],"MIBR":["mibr","made in brazil"],"BIG":["big"],"Team EnVyUs":["team envyus","envyus","envy","team envy"],"Gambit":["gambit","gambit esports","gambit gaming"],"ENCE":["ence","ence esports"],"Renegades":["renegades"],"paiN":["pain gaming","pain"],"TYLOO":["tyloo","tyloo.raw"],"The MongolZ":["the mongolz"],"Dignitas":["dignitas","team dignitas"],"North":["north"],"GamerLegion":["gamerlegion","team gamerlegion"],"SK Gaming":["sk gaming","sk"],"Luminosity":["luminosity gaming","luminosity"],"OpTic":["optic gaming","optic"],"Evil Geniuses":["evil geniuses","eg"],"VeryGames":["verygames","team verygames"],"LDLC":["team ldlc","team ldlc.com","ldlc"],"Aurora":["aurora gaming","aurora"],"Eternal Fire":["eternal fire"],"forZe":["forze","forze esports"],"Monte":["monte"],"9INE":["9ine"],"mTw":["mtw","mtw.de"],"Epsilon":["epsilon esports","epsilon"],"Copenhagen Flames":["copenhagen flames"],"OG":["og"],"Movistar Riders":["movistar riders"],"Sprout":["sprout"],"GODSENT":["godsent"],"AVANGAR":["avangar"],"Nemiga":["nemiga gaming","nemiga"],"Kinguin":["team kinguin"],"AGO":["ago","ago esports"],"iBUYPOWER":["ibuypower","team ibuypower"],"NRG":["nrg","nrg esports"],"Immortals":["immortals"],"TSM":["tsm","team solomid"],"Apeks":["apeks"],"3DMAX":["3dmax"],"PENTA Sports":["penta sports","penta"],"FlipSid3":["flipsid3","flipsid3 tactics"],"Imperial":["imperial esports","imperial.br"],"Team Falcons":["team falcons","falcons"],"B8":["b8"],"PARIVISION":["parivision","pvision"],"BetBoom":["betboom team","bb team","betboom","betboom"],"100 Thieves":["100 thieves"],"Vega Squadron":["vega squadron"],"ALTERNATE aTTaX":["alternate attax"],"ESC Gaming":["esc gaming","esc"],"Titan":["titan","titan esports"],"Copenhagen Wolves":["copenhagen wolves"],"Lynn Vision":["lynn vision gaming","lynn vision"],"Wildcard":["wildcard","wildcard gaming"]}
CAN={v:k for k,l in SAME.items() for v in l}
STAGE=re.compile(r"Qualifier|Groups?\b|Online Stage|Regular Season|Regional Major Rankings|Leaderboard")
for p in P:
    f=p["full"]; p["st"]=[e for e in f["stier"] if not STAGE.search(e["e"])]
    p["cs"]=set(f["countries"])|{p["country"]}
    p["all"]={canon(x["t"]) for x in f["teams"]+f["stier"]+p["ev"]}
    p["sw"]={e["e"] for e in p["st"] if e.get("pl")=="1"}|{e["e"] for e in p["ev"] if e["pl"]=="1"}
    p["sn"]=len({e["e"] for e in p["st"]}|{e["e"] for e in p["ev"]}); p["y"]=f["years"] or [0,0]
# --- MVP
sec=stats[stats.index("HLTV  Major MVP"):stats.index("===Titles Won per")]
mvp=re.findall(r"\{\{player\|([^|}]+)",sec); assert len(mvp)==25,len(mvp)
# --- проверка титулов по независимой таблице
sec=stats[stats.index("===Titles Won per"):stats.index("===Rookie Winners")]
tab={low(n):int(c) for n,c in re.findall(r"\{\{player\|([^|}]+)[^\n]*\n\|class=\"bg-first\" align=center\|'''(\d+)'''",sec)}
flag=lambda p:p["country"]
wins=lambda p:sum(e["pl"]=="1" for e in p["ev"]); fins=lambda p:sum(e["pl"] in("1","2") for e in p["ev"])
semis=lambda p:sum(e["pl"] in("1","2","3-4") for e in p["ev"])
mine={low(p["nick"]):wins(p) for p in P if wins(p)}
print("titles diff:",{k:(tab.get(k),mine.get(k)) for k in tab.keys()|mine.keys() if tab.get(k)!=mine.get(k)})
for ev in {e["e"] for p in P for e in p["ev"]}:
    for pl in "12": assert sum(e["e"]==ev and e["pl"]==pl for p in P for e in p["ev"])==5,(ev,pl)
yr=lambda e:int(e["d"][:4]); teams=lambda p:{e["t"] for e in p["ev"]}; N=lambda p:len({e["e"] for e in p["ev"]})
isM=lambda p:any(low(p["nick"])==low(m) for m in mvp) and wins(p)+fins(p)>0 and not(p["nick"]=="niko")
STAR={"s1mple":60,"ZywOo":60,"donk":60,"NiKo":55,"m0NESY":55,"device":45,"coldzera":40,"FalleN":45,"kennyS":35,"GeT_RiGhT":40,"f0rest":35,"olofmeister":35,"karrigan":35,"ropz":35,"shox":25,"pashaBiceps":40,"electroNic":30,"sh1ro":30,"b1t":30,"Zeus":30,"GuardiaN":25,"flusha":15,"JW":10,"TaZ":20,"NEO":20,"Snax":15,"Jame":25,"Magisk":15,"dupreeh":20,"Xyp9x":15,"gla1ve":20,"molodoy":30,"apEX":20,"EliGE":15,"Twistzz":20,"rain":20,"broky":15,"tarik":25,"Stewie2K":25,"Edward":15,"flamie":15,"Boombl4":15,"Perfecto":12,"Hobbit":12,"HObbit":12,"AdreN":8,"Dosia":15,"cadiaN":15,"XANTARES":15,"woxic":10,"huNter-":12,"frozen":12,"KSCERATO":15,"yuurih":10,"Aleksib":15,"chopper":12,"magixx":8,"zont1x":8,"iM":8,"jL":10,"w0nderful":10,"stavn":8,"nafany":8,"Ax1Le":15,"fer":10,"TACO":8,"kNgV-":6,"tabseN":8,"YEKINDAR":12,"Kjaerbye":6,"SHOX":0,
  # правки после просмотра 20 заданий: новые звёзды выше
  "kyousuke":25,"torzsi":20,"bubble":6,"zonic":28}
# точечно: игрок известен, но связь с заданием неочевидна. (ключ задания, ник): редкость
FIX={("mate:f0rest","mezii"):2,("team:Team Spirit","mir"):2}
STARP={}                                                  # STAR относится к самому титулованному из тёзок
for n in STAR:
    c=[p for p in P if p["nick"]==n]
    if c: STARP[id(max(c,key=lambda p:(len(p["ev"]),p["sn"])))]=STAR[n]
def fame(p):
    """S-tier турниры и победы, мейджоры, свежесть карьеры + ручная поправка STAR"""
    if not p["sn"] and not p["ev"]: return min(3,(p["y"][1]-p["y"][0])*.2)
    fresh=max(0,p["y"][1]-2016)*.8
    return STARP.get(id(p),0)+min(30,p["sn"]*.2)+min(20,len(p["sw"])*.8)+N(p)*1.5+wins(p)*4+(fins(p)-wins(p))*2+fresh
for p in P: p["f"]=fame(p)
KNOWN,LEG,DIM=22,55,9                                     # ниже KNOWN не бывает попаданием, ниже DIM - только эйс
ACE=20; ACES=3                                            # общий порог: с известностью ACE и выше эйса не бывает ни в одном задании; меньше ACES эйсов - задание снято
def recent(p):
    """звезда последних трёх лет (S-tier с 2024 года): был в составе победителя и сыграл 12+ турниров, или трижды дошёл до полуфинала, или сыграл 30+"""
    e=[x for x in p["st"] if x["e"] in EV and EV[x["e"]]["d"][:4]>="2024"]; pl=[x.get("pl") for x in e]
    return len(e)>=12 and "1" in pl or sum(x in("1","2","3-4") for x in pl)>=3 or len(e)>=30
for p in P: p["noace"]=p["f"]>=ACE or wins(p)>0 or isM(p) or recent(p)
by={}
for p in P:
    k=p["nick"]; by.setdefault(k,[]).append(p)
def star(n,c=None):
    r=[p for p in by[n] if not c or p["country"]==c]; assert len(r)==1,(n,[(x["country"],teams(x)) for x in by[n]]); return r[0]
OLDKEYS=set(json.load(open("prompt_ids.json")).values())
Q=[]
def q(key,f,*params,major=True):
    key,cat,text=make(key,params)
    a=[i for i,p in enumerate(P) if (p["ev"] or not major) and f(p)]
    known=sum(P[i]["f"]>=KNOWN for i in a)
    if len(a)<8 or known<3: print("skip",len(a),known,text["ru"]); return
    a.sort(key=lambda i:(-P[i]["f"],P[i]["nick"])); n=len(a)
    h=max(2,round(n*(.4 if n<40 else .25))); h=min(h,30); s=max(h+2,round(n*(.75 if n<40 else .55))); s=min(s,90)
    tier=[]
    for r,i in enumerate(a):
        f_=P[i]["f"]; t=1 if r<h else 2 if r<s else 3
        if t==1 and f_<KNOWN and r>1: t=2
        if t==2 and f_<DIM and r>4: t=3
        tier.append(t)
    for (w,n_),v in FIX.items():
        if w==key: tier=[v if P[i]["nick"]==n_ else t for i,t in zip(a,tier)]
    tier=[2 if t==3 and P[i]["noace"] else t for i,t in zip(a,tier)]
    off=tier.count(3)<ACES                                # снятое задание остаётся в базе ради сыгранных партий и вызовов, но больше не выпадает
    if off and key not in OLDKEYS: return
    Q.append(dict(k=key,t=text,a=[[i,t] for i,t in zip(a,tier)],c=cat,off=off))
G={"NAVI":["natus vincere"],"G2":["g2"],"Ninjas in Pyjamas":["ninjas in pyjamas"],"fnatic":["fnatic"],"Team Liquid":["liquid"],"FaZe":["faze"],"Virtus.pro (или Outsiders)":["virtus.pro","outsiders"],"Cloud9":["cloud9"],"Astralis":["astralis"],"Vitality":["vitality"],"FURIA":["furia"],"Team Spirit":["spirit"],"MOUZ (или mousesports)":["mousesports","mouz"],"Complexity":["complexity"],"FlipSid3":["flipsid3"],"Heroic":["heroic"],"MIBR":["mibr"],"BIG":["big"],"HellRaisers":["hellraisers"],"Team EnVyUs":["envyus"],"Gambit":["gambit"],"ENCE":["ence"],"Renegades":["renegades"],"Imperial":["imperial.br"],"paiN":["pain"],"TYLOO":["tyloo"],"The MongolZ":["the mongolz"],"Dignitas":["dignitas"],"North":["north"],"GamerLegion":["gamerlegion"],"Titan":["titan"],"Vega Squadron":["vega squadron"],"Falcons":["falcons"]}
for n,t in G.items(): q("major_team",lambda p:teams(p)&set(t),team(n))
for c in ["Russia","Denmark","Sweden","France","Ukraine","Poland","Germany","Finland","Kazakhstan","Norway","Turkey","United Kingdom","Brazil","United States","Canada","Australia","China","Mongolia","Israel","Netherlands","Argentina","Romania","Slovakia","Belgium","Spain"]: q("major_land",lambda p:c in p["cs"],land(c))
CIS={"Russia","Ukraine","Kazakhstan","Belarus","Uzbekistan","Azerbaijan"}
q("major_win",lambda p:wins(p))
q("major_win2",lambda p:wins(p)>1)
q("major_lostfin",lambda p:fins(p)>wins(p))
q("major_fin_nowin",lambda p:fins(p) and not wins(p))
q("major_semi_nofin",lambda p:semis(p) and not fins(p))
q("major_mvp",isM)
q("major_win_nomvp",lambda p:wins(p) and not isM(p))
q("major_win_cs2",lambda p:any(e["pl"]=="1" and yr(e)>=2024 for e in p["ev"]))
q("major_win_years",lambda p:any(e["pl"]=="1" and yr(e)<=2016 for e in p["ev"]),same("years","2013–2016"))
q("major_win_years",lambda p:any(e["pl"]=="1" and 2017<=yr(e)<=2023 for e in p["ev"]),same("years","2017–2023"))
q("major_win_cis",lambda p:wins(p) and p["country"] in CIS)
q("major_win_nord",lambda p:wins(p) and p["country"] in("Denmark","Sweden"))
q("major_win_amer",lambda p:wins(p) and p["country"] in("Brazil","United States","Canada","Argentina","Chile","Uruguay","Guatemala"))
q("major_semi_land",lambda p:semis(p) and p["country"]=="France",land("France"))
q("major_semi_land",lambda p:semis(p) and p["country"]=="Brazil",land("Brazil"))
q("major_semi_land",lambda p:semis(p) and p["country"]=="Russia",land("Russia"))
q("major_count",lambda p:N(p)>=10,both("10","n_loc","десяти","ten"))
q("major_count",lambda p:N(p)>=15,both("15","n_loc","пятнадцати","fifteen"))
q("major_teams",lambda p:len(teams(p))>=3,both("3","n_teams","три разные команды","three"))
q("major_teams",lambda p:len(teams(p))>=5,both("5","n_teams","пять разных команд","five"))
q("major_nosemi",lambda p:N(p)>=5 and not semis(p))
q("major_first",lambda p:any(e["e"]=="DreamHack/2013/Winter" for e in p["ev"]))
q("major_eras",lambda p:min((yr(e) for e in p["ev"]))<=2015 and max((yr(e) for e in p["ev"]))>=2021)
for y in (2016,2018,2019,2022,2024,2026): q("major_year",lambda p:any(yr(e)==y for e in p["ev"]),same("year",y))
q("major_debut",lambda p:min((yr(e) for e in p["ev"]))==2026,same("year",2026))
q("major_event",lambda p:any(e["e"]=="PGL/2021/Stockholm" for e in p["ev"]),same("event","PGL Major Stockholm 2021"))
q("major_event",lambda p:any(e["e"]=="PGL/2017/Krakow" for e in p["ev"]),same("event","PGL Major Kraków 2017"))
q("major_ua_notnavi",lambda p:p["country"]=="Ukraine" and teams(p)-{"natus vincere"})
q("major_dk_notast",lambda p:p["country"]=="Denmark" and "astralis" not in teams(p))
q("major_se_not",lambda p:p["country"]=="Sweden" and not teams(p)&{"fnatic","ninjas in pyjamas"})
q("major_g2_notfr",lambda p:"g2" in teams(p) and p["country"]!="France")
q("major_digit",lambda p:re.search(r"\d",p["nick"]))
q("major_short",lambda p:len(p["nick"])<=3)
q("major_long",lambda p:len(p["nick"])>=9)
for L in "SKNFTBMRJADH": q("major_letter",lambda p:p["nick"][0].upper()==L,same("letter",L))
q("major_win_digit",lambda p:wins(p) and re.search(r"\d",p["nick"]))
def mates(n,c=None):
    s=star(n,c); k={(e["e"],e["t"]) for e in s["ev"]}
    q("major_mate",lambda p:p is not s and any((e["e"],e["t"]) in k for e in p["ev"]),same("nick",n))
for n,c in [("s1mple",0),("NiKo","Bosnia and Herzegovina"),("karrigan",0),("FalleN",0),("device",0),("olofmeister",0),("Zeus","Ukraine"),("GuardiaN",0),("ropz",0),("shox",0),("apEX",0),("ZywOo",0),("coldzera",0),("electroNic",0),("kennyS",0),("Twistzz",0),("GeT_RiGhT",0),("Snax",0),("Jame",0),("m0NESY",0)]: mates(n,c)
# ================= задания по всей карьере =================
nat=lambda p,c:c in p["cs"]
DUP={"HellRaisers","GamerLegion","Titan","North","Renegades","Imperial","FlipSid3","TYLOO","Copenhagen Wolves","ESC Gaming","Sprout","Copenhagen Flames"}   # почти то же, что задание про мейджоры, или мало кому знакомо
for t in SAME:
  if t not in DUP: q("team",lambda p:t in p["all"],team(t),major=False)
for t,c in [("NAVI","Ukraine"),("NAVI","Russia"),("fnatic","Sweden"),("Virtus.pro (или Outsiders)","Poland"),("G2","France"),("Astralis","Denmark"),("FaZe","Denmark"),("MOUZ (или mousesports)","Germany"),("Vitality","France"),("Ninjas in Pyjamas","Sweden"),("Team Liquid","United States"),("Cloud9","United States"),("Heroic","Denmark"),("SK Gaming","Sweden"),("Complexity","United States"),("Team Spirit","Russia"),("ENCE","Finland"),("BIG","Germany"),("Dignitas","Denmark"),("MIBR","Brazil")]:
    q("team_notland",lambda p:t in p["all"] and not nat(p,c),team(t),land(c),major=False)
for c,t in [("Denmark","MOUZ (или mousesports)"),("Denmark","fnatic"),("Denmark","Ninjas in Pyjamas"),("Denmark","Dignitas"),("Sweden","SK Gaming"),("Brazil","SK Gaming"),("France","G2"),("France","LDLC"),("Ukraine","HellRaisers"),("Russia","Virtus.pro (или Outsiders)"),("Poland","Virtus.pro (или Outsiders)"),("United States","Evil Geniuses"),("Russia","NAVI"),("Ukraine","NAVI"),("Brazil","Luminosity")]:
    q("land_team",lambda p:t in p["all"] and nat(p,c),land(c),team(t),major=False)
pairs=[]
big=[t for t in SAME]
for x in range(len(big)):
    for y in range(x+1,len(big)):
        a=[p for p in P if big[x] in p["all"] and big[y] in p["all"]]; k=sum(p["f"]>=KNOWN for p in a)
        if len(a)>=9 and k>=4: pairs.append((sum(sorted((p["f"] for p in a),reverse=True)[:5]),big[x],big[y]))
use=collections.Counter(); n=0
for _,x,y in sorted(pairs,reverse=True):
    if use[x]<4 and use[y]<4 and n<18: q("two_teams",lambda p:x in p["all"] and y in p["all"],team(x),team(y,"team2"),major=False); use[x]+=1; use[y]+=1; n+=1
def spans(p): return [(canon(x["t"]),x["f"],x["to"],x.get("x",0)) for x in p["full"]["teams"] if x.get("f") and x.get("to")]
def together(s):
    """-> f(p): играл ли p вместе с s (один состав турнира или пересечение сроков в команде)"""
    sp=spans(s); ev={(e["e"],canon(e["t"])) for e in s["full"]["stier"]}|{(e["e"],canon(e["t"])) for e in s["ev"]}
    def f(p):
        if p is s: return False
        if any((e["e"],canon(e["t"])) in ev for e in p["full"]["stier"]+p["ev"]): return True
        return any(t==u and (a<d and c_<b or (x or y) and a<=d and c_<=b) for t,a,b,x in sp for u,c_,d,y in spans(p))
    return f
def career_mates(n,c=None): q("mate",together(star(n,c)),same("nick",n),major=False)
star=lambda n,c=None:max((p for p in by[n] if not c or p["country"]==c),key=lambda p:(len(p["ev"]),p["sn"]))
for n in ["f0rest", "NEO", "TaZ", "pashaBiceps", "dupreeh", "flusha", "JW", "rain", "EliGE", "huNter-", "Magisk", "frozen", "donk", "sh1ro", "b1t", "Boombl4", "Aleksib", "cadiaN", "KSCERATO", "XANTARES", "gla1ve"]: career_mates(n)
for c in ["Russia","Denmark","Sweden","France","Ukraine","Poland","Germany","Finland","Brazil","United States","China","Turkey","Canada","Australia"]:
    q("awp_land",lambda p:nat(p,c) and "awp" in p["full"]["roles"],land(c),major=False); q("igl_land",lambda p:nat(p,c) and "igl" in p["full"]["roles"],land(c),major=False)
q("awp_win",lambda p:p["sw"] and "awp" in p["full"]["roles"],major=False)
q("igl_win",lambda p:p["sw"] and "igl" in p["full"]["roles"],major=False)
q("awp_igl",lambda p:{"awp","igl"}<=set(p["full"]["roles"]),major=False)
q("s_win",lambda p:p["sw"],major=False)
for k in (5,10,20): q("s_win_n",lambda p:len(p["sw"])>=k,same("n",k),major=False)
q("s_win_nomajor",lambda p:p["sw"] and not p["ev"],major=False)
q("major_nos",lambda p:p["ev"] and not p["sw"],major=False)
for a_,b_ in [(2012,2015),(2016,2019),(2020,2023),(2024,2026)]:
    q("s_win_years",lambda p:any(a_<=int(EV[e]["d"][:4])<=b_ for e in p["sw"] if e in EV),same("years",f"{a_}–{b_}"),major=False)
for c in ["Russia","Ukraine","Denmark","Sweden","France","Poland","Brazil","United States","Germany","Finland","Norway","Turkey"]: q("s_win_land",lambda p:p["sw"] and nat(p,c),land(c),major=False)
gm=lambda p:set(p["full"]["games"]); real=lambda p:p["sn"]>0
q("cs2_nomajor",lambda p:"cs2" in gm(p) and not p["ev"] and real(p),major=False)
for L in "CEGLPVWXZ": q("s_letter",lambda p:p["nick"][:1].upper()==L and real(p),same("letter",L),major=False)
q("s_digit",lambda p:re.search(r"\d",p["nick"]) and real(p),major=False)
live=lambda k:next((not x["off"] for x in Q if x["k"]==k),None)            # есть ли уже похожее задание в игре
# ================= замена снятых: общий порог убрал из них все эйсы =================
for y in (2014,2015,2017,2021,2023,2025): q("major_year",lambda p:any(yr(e)==y for e in p["ev"]),same("year",y))
for y in (2018,2019,2021,2022,2024,2025): q("major_debut",lambda p:p["ev"] and min(yr(e) for e in p["ev"])==y,same("year",y))
for e_,n_ in [("ESL/One/2015/Cologne","ESL One: Cologne 2015"),("MLG/2016/Columbus","MLG Columbus 2016"),("ELEAGUE/2017/Major","ELEAGUE Major Atlanta 2017"),("ELEAGUE/2018/Major","ELEAGUE Major Boston 2018"),("FACEIT/2018/Major","FACEIT Major London 2018"),("Intel Extreme Masters/Season XIII/World Championship","IEM Katowice Major 2019"),("StarLadder/2019/Major","StarLadder Berlin Major 2019"),("PGL/2022/Antwerp","PGL Major Antwerp 2022"),("Intel Extreme Masters/2022/Rio","IEM Rio Major 2022"),("BLAST/Major/2023/Paris","BLAST.tv Paris Major 2023"),("PGL/2024/Copenhagen","PGL Major Copenhagen 2024"),("Perfect World/Major/2024/Shanghai","Perfect World Shanghai Major 2024"),("BLAST/Major/2025/Austin","BLAST.tv Austin Major 2025"),("StarLadder/2025/Major","StarLadder Budapest Major 2025")]:
    q("major_event",lambda p:any(e["e"]==e_ for e in p["ev"]),same("event",n_))
q("major_once",lambda p:N(p)==1)
for n in ["s1mple","NiKo","ropz","ZywOo","coldzera","electroNic","m0NESY","GuardiaN","GeT_RiGhT","Snax","Zeus","FalleN","karrigan","device","olofmeister"]:
    if not live(f"major_mate:{n}"): career_mates(n)
have={x["k"] for x in Q}
for t in ["North","Titan","Renegades","Imperial","HellRaisers","FlipSid3","TYLOO","GamerLegion"]:
    if not live(f"major_team:{t}"): q("team",lambda p:t in p["all"],team(t),major=False)
for c in ["Russia","Ukraine","Brazil","Sweden","Denmark","France","Poland","United States","Germany","Finland"]: q("s_land",lambda p:nat(p,c) and p["sn"]>0,land(c),major=False)
for L in "GPE": q("major_letter",lambda p:p["nick"][0].upper()==L,same("letter",L))
fresh_=0
for _,x,y in sorted(pairs,reverse=True):                   # пары команд: с запасом эйсов, каждая команда не больше чем в четырёх
    key=f"two_teams:{team(x)[0]}:{team(y)[0]}"
    if key in have or use[x]>5 or use[y]>5 or fresh_>=12: continue
    if sum(not p["noace"] for p in P if x in p["all"] and y in p["all"])<ACES: continue
    k=len(Q); q("two_teams",lambda p:x in p["all"] and y in p["all"],team(x),team(y,"team2"),major=False)
    if len(Q)>k: use[x]+=1; use[y]+=1; fresh_+=1
ids=set()
for x in Q:
    assert not ids&{x["k"],*x["t"].values()}; ids|={x["k"],*x["t"].values()}; assert x["off"] or {t for _,t in x["a"]}=={1,2,3}
    assert not re.search("[А-Яа-яЁё]",x["t"]["en"]) and not re.search("[{}]|None",x["t"]["ru"]+x["t"]["en"]),x["t"]
T={"natus vincere":"NAVI","g2":"G2","ninjas in pyjamas":"NIP","liquid":"Liquid","faze":"FaZe","virtus.pro":"Virtus.pro","the one":"1win","mousesports":"mousesports","mouz":"MOUZ","big":"BIG","mibr":"MIBR","ence":"ENCE","pain":"paiN","tyloo":"TYLOO","envyus":"EnVyUs","sk":"SK","clg":"CLG","ibuypower":"iBUYPOWER","imperial.br":"Imperial","flipsid3":"FlipSid3","hellraisers":"HellRaisers","furia":"FURIA","fnatic":"fnatic","the mongolz":"The MongolZ","gamerlegion":"GamerLegion","ldlc":"LDLC","lgb":"LGB","nrg":"NRG","og":"OG","tsm":"TSM","eg":"Evil Geniuses","dat":"dAT","fut":"FUT","ihc":"IHC","koi":"KOI","saw":"SAW","esc":"ESC","b8":"B8","m80":"M80","avangar":"AVANGAR","verygames":"VeryGames","myxmg":"mousesports","betboom":"BetBoom","bb team":"BetBoom","parivision":"PARIVISION","pvision":"PARIVISION","forze":"forZe","godsent":"GODSENT","red canids":"RED Canids","intz":"INTZ","flyquest":"FlyQuest"}
T["myxmg"]="myXMG"
SHOW={"Virtus.pro (или Outsiders)":"Virtus.pro","MOUZ (или mousesports)":"MOUZ"}
def best(p):
    c=collections.Counter(); orig={}
    for e in p["full"]["stier"]+p["full"]["teams"]: k=canon(e["t"]); c[k]+=1; orig.setdefault(k,re.sub(r"<[^>]+>","",e["t"]))
    for e in p["ev"]: c[canon(e["t"])]+=1
    return ", ".join(SHOW.get(t,t) if t in SAME else orig.get(t,T.get(t,t)) for t,_ in c.most_common(2))
print("в игре:",collections.Counter(x["c"] for x in Q if not x["off"]),"снято:",sum(x["off"] for x in Q))
inq={i for x in Q for i,_ in x["a"]}
# --- разделы коллекции. В альбоме только те, кого можно назвать хотя бы в одном задании
import html
RU=dict(l.split("=") for l in """
Russia=Россия|Brazil=Бразилия|United States=США|Denmark=Дания|Sweden=Швеция|Ukraine=Украина|France=Франция|Germany=Германия
Poland=Польша|Finland=Финляндия|China=Китай|United Kingdom=Великобритания|Canada=Канада|Mongolia=Монголия|Australia=Австралия|Kazakhstan=Казахстан
Norway=Норвегия|Turkey=Турция|Portugal=Португалия|Spain=Испания|Argentina=Аргентина|Serbia=Сербия|Belgium=Бельгия|Bulgaria=Болгария
Romania=Румыния|South Africa=ЮАР|Czech Republic=Чехия|Lithuania=Литва|Hungary=Венгрия|Thailand=Таиланд|Slovakia=Словакия|Belarus=Беларусь
Kosovo=Косово|Netherlands=Нидерланды|New Zealand=Новая Зеландия|Albania=Албания|Israel=Израиль|Estonia=Эстония|India=Индия|Philippines=Филиппины
Chile=Чили|North Macedonia=Северная Македония|Vietnam=Вьетнам|Malaysia=Малайзия|South Korea=Южная Корея|Latvia=Латвия|Algeria=Алжир|Mexico=Мексика
Japan=Япония|Bosnia and Herzegovina=Босния и Герцеговина|Greece=Греция|Jordan=Иордания|Switzerland=Швейцария|Uruguay=Уругвай|Indonesia=Индонезия|Ireland=Ирландия
Azerbaijan=Азербайджан|Italy=Италия|Guatemala=Гватемала|Armenia=Армения|Kyrgyzstan=Киргизия|Lebanon=Ливан|Morocco=Марокко|Colombia=Колумбия
Montenegro=Черногория|Malta=Мальта|Uzbekistan=Узбекистан|Hong Kong=Гонконг|Taiwan=Тайвань|El Salvador=Сальвадор|Saudi Arabia=Саудовская Аравия|Peru=Перу
Austria=Австрия|Luxembourg=Люксембург|Iraq=Ирак|Iceland=Исландия|Georgia=Грузия|Palestine=Палестина|United Arab Emirates=ОАЭ|Tajikistan=Таджикистан""".strip().replace(chr(10),"|").split("|"))
RU.update(l.split("=") for l in "Singapore=Сингапур|Somalia=Сомали|Faroe Islands=Фарерские острова|Syria=Сирия|Slovenia=Словения|Turkmenistan=Туркмения|Cambodia=Камбоджа|Kuwait=Кувейт|Pakistan=Пакистан|Ecuador=Эквадор|Venezuela=Венесуэла|Afghanistan=Афганистан|Iran=Иран|Croatia=Хорватия|Sudan=Судан|Tunisia=Тунис".split("|"))
RU.update({"Czechia":"Чехия","Czech":"Чехия","ru":"Россия"}); NOLAND={"xx","Non-representing"}
EN={v:k for k,v in reversed(RU.items())}; EN["Чехия"]="Czechia"; EN["Россия"]="Russia"   # английское название для коллекции
def lands(p): return list(dict.fromkeys(RU[c] for c in [p["full"]["countries"][0],*sorted(p["cs"])] if c not in NOLAND))
LC=collections.Counter(c for i in inq for c in lands(P[i])); LANDS=[c for c,_ in sorted(LC.items(),key=lambda x:(-x[1],x[0]))]
TEAMS=[SHOW.get(t,t) for t in SAME]; TI={t:k for k,t in enumerate(SAME)}
def evname(e): return re.sub(r"\s+"," ",html.unescape(EV[e]["n"]).replace("\u2060","")).replace("Intel Extreme Masters","IEM").strip()
MJS=sorted({(e["d"],e["e"]) for p in P for e in p["ev"] if e["pl"]=="1"}); MI={e:k for k,(_,e) in enumerate(MJS)}; assert len(MI)==25
def rec(i,p):
    d=dict(id=p["full"]["id"],n=p["nick"]); alt=[a for a in dict.fromkeys(p["full"]["alt"]) if a.lower()!=p["nick"].lower() and 2<len(re.sub(r"\W","",a)) and len(a)<25]
    if alt: d["a"]=alt
    if i in inq:
        d["i"]=best(p); d["f"]=round(p["f"]); d["c"]=[LANDS.index(c) for c in lands(p)]; d["t"]=[TI[t] for t in SAME if t in p["all"]]
        w=sorted({MI[e["e"]] for e in p["ev"] if e["pl"]=="1"})
        if w: d["W"]=w
    if p["ev"]: d["m"]=N(p); d["w"]=wins(p)
    return d
# постоянные id: у игрока номер страницы Liquipedia (не меняется при переименовании), у задания id из реестра
from ids import assign
REG=json.load(open("prompt_ids.json")); PID=assign([x["k"] for x in Q],REG); json.dump(REG,open("prompt_ids.json","w"),ensure_ascii=False,indent=0)
D=dict(players=[rec(i,p) for i,p in enumerate(P)],prompts=[dict(id=k,t=x["t"],a=x["a"],c=x["c"],**({"z":1} if x["off"] else {})) for k,x in zip(PID,Q)],teams=TEAMS,lands=[dict(ru=c,en=EN[c]) for c in LANDS],majors=[evname(e) for _,e in MJS],past=json.load(open("past.json"))["ace"])
assert len({p["id"] for p in D["players"]})==len(P) and len(set(PID))==len(Q)
json.dump(D,open("db.json","w"),ensure_ascii=False,separators=(",",":"))
# --- порядок дней
import sys,careers
if "--replan" in sys.argv:
    import schedule
    full_=careers.full(); schedule.plan({p["full"]["id"]:p["f"] for p in P},lambda i:(lambda c:not c[1] and 3<=len(c[0])<=10)(careers.career(full_[i])))
# --- режим «Кто в дыму?»
import smoke
_t={}
def mates(s,p): return _t.setdefault(id(s),together(s))(p)
SM,_,_=smoke.build(P,canon,lambda k,t:SHOW.get(k,k) if k in SAME else re.sub(r"<[^>]+>|\s*\([^)]*team\)","",t),mates,lands,EN,LANDS)
print("дым:",len(SM["order"]),"загадываемых,",len(SM["teams"]),"команд,",len(json.dumps(SM,ensure_ascii=False,separators=(",",":"))),"знаков")
# --- режим «Трансферы»
for i,p in enumerate(P): p["inq"]=i in inq
TD,_=careers.build(P,canon,lambda k,t:SHOW.get(k,k) if k in SAME else re.sub(r"<[^>]+>","",t))
print("трансферы:",len(TD["order"]),"загадываемых,",len(TD["teams"]),"команд,",len(json.dumps(TD,ensure_ascii=False,separators=(",",":"))),"знаков")
print(len(Q),"prompts",len(json.dumps(D,ensure_ascii=False)))
for x in Q: print(len(x["a"]),x["t"]["ru"],"/",x["t"]["en"],"|",*[",".join([P[i]["nick"] for i,t in x["a"] if t==k][:5]) for k in(1,2,3)],sep="  ")
