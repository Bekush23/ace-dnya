"""Данные режима «Кто в дыму?» -> smoke.json. Вызывается в конце build_db.py: там уже посчитаны игроки P.
Даты рождения: birth.json {номер игрока: дата}, взяты с тех же страниц Liquipedia (python3 smoke.py birth, сеть не нужна).
Порядок загадывания: smoke_order.json. Строки не переставлять и не удалять, новых игроков дописывать в конец."""
import collections,json,os,re,sys
HERE=os.path.dirname(os.path.abspath(__file__)); J=lambda n:os.path.join(HERE,n)
SKIP={"zonic"}                                            # известен как тренер, по игровым данным не угадать
COUNT=180                                                 # сколько игроков загадываем
SG="PGL/2026/Singapore"; SG58={"spirit","vitality","ninjas in pyjamas","fut"}  # PGL/2026/Singapore/Playoffs: проиграли в четвертьфиналах
STAND=re.compile(r"stand|trial|backup|^sub",re.I)
b36=lambda n,w:(lambda s:s.rjust(w,"0"))("".join(reversed([("0123456789abcdefghijklmnopqrstuvwxyz"[n//36**k%36]) for k in range(w)])))
def births():
    import lp_api
    def off(*a): sys.exit("страницы нет в кэше data/raw")
    lp_api._open=off
    from load_full import load
    from load_missing import missing
    from wikitext import clean,templates
    ids={p["id"] for p in json.load(open(J("players_full.json")))["players"]}; out={}
    for i,p in {**missing(),**load()[1]}.items():
        t=templates(clean(p["text"]),"Infobox player") if i in ids else []
        m=t and re.fullmatch(r"(\d{4})-(\d\d?)-(\d\d?)",t[0][1].get("birth_date","").strip())
        if m and 1970<=int(m[1])<=2015 and 1<=int(m[2])<=12 and 1<=int(m[3])<=31: out[i]=f"{m[1]}-{int(m[2]):02}-{int(m[3]):02}"
    json.dump(dict(sorted(out.items())),open(J("birth.json"),"w"),indent=0); print("дат рождения:",len(out),"из",len(ids))
def last(p):
    """последняя команда, за которую играл: замены, пробы, запас и молодёжные составы не считаются, если есть что-то ещё"""
    h=[x for x in p["full"]["teams"] if x.get("to")]
    for bad in (lambda x:STAND.search(x.get("s","")),lambda x:"nactive" in x.get("s",""),lambda x:re.search("academy|talent|junior",x["t"],re.I)): h=[x for x in h if not bad(x)] or h
    return max(h,key=lambda x:(x["to"],x["f"]))["t"] if h else None
RANK={"1":5,"2":4,"3-4":3,"5-8":2,"":1}                   # ступени лучшего места; 0 - на мейджоре не играл
def best(p): return max((RANK["5-8" if e["e"]==SG and not e["pl"] and e["t"] in SG58 else e["pl"]] for e in p["ev"]),default=0)
def build(P,canon,name,mates,lands,EN,LANDS):
    import datetime
    B={int(k):v for k,v in json.load(open(J("birth.json"))).items()}; day=lambda s:(datetime.date.fromisoformat(s)-datetime.date(1970,1,1)).days
    LT=[last(p) for p in P]; key=[canon(t) if t else None for t in LT]; T={}; L=list(LANDS)
    for k,t in zip(key,LT):
        if k and k not in T: T[k]=name(k,t)
    TK=list(T); C=[]
    for p in P:
        c=lands(p)
        if c and c[0] not in L: L.append(c[0])
        C.append(L.index(c[0]) if c else None)
    first=[min((int(e["d"][:4]) for e in p["ev"]),default=0) for p in P]
    full=[i for i,p in enumerate(P) if p["ev"] and key[i] and C[i] is not None and p["full"]["id"] in B]
    ids={p["full"]["id"]:i for i,p in enumerate(P)}; F=J("smoke_order.json"); order=json.load(open(F)) if os.path.exists(F) else []
    if not order:
        import random
        order=[P[i]["full"]["id"] for i in sorted((i for i in full if P[i]["nick"] not in SKIP),key=lambda i:(-P[i]["f"],P[i]["nick"]))[:COUNT]]; random.Random(2026).shuffle(order); json.dump(order,open(F,"w"))
    who=[ids[x] for x in order]; assert len(set(order))==len(order) and not set(who)-set(full),[P[i]["nick"] for i in set(who)-set(full)]
    n=sum(1 for p in P if p["ev"]); assert all(p["ev"] for p in P[:n])
    D=dict(lands=[dict(ru=c,en=EN[c]) for c in L[len(LANDS):]],   # продолжение списка стран из db.json
        teams=[T[k] for k in TK],
        c="".join("zz" if c is None else b36(c,2) for c in C),t="".join("zzz" if not k else b36(TK.index(k),3) for k in key),b="".join(b36(day(B[p["full"]["id"]]),3) if p["full"]["id"] in B else "zzz" for p in P),
        y="".join(b36(first[i]-2013,1) for i in range(n)),p="".join(str(best(p)) for p in P[:n]),order=order,
        was=[[k for k,t in enumerate(TK) if t in P[i]["all"]] for i in who],mates=[(lambda a:[y-x for x,y in zip([0]+a,a)])([j for j,p in enumerate(P) if j!=i and mates(P[i],p)]) for i in who])   # шаги между номерами
    json.dump(D,open(J("smoke.json"),"w"),ensure_ascii=False,separators=(",",":")); return D,who,full
if __name__=="__main__" and sys.argv[1:]==["birth"]: births()
