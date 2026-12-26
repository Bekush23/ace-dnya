"""Карьеры для режима «Трансферы»: цепочка команд с годами по истории со страниц игроков Liquipedia (кэш data/raw, сеть не нужна).
Одна карточка = одна команда подряд: основа, запас, аренда и замена в ней склеены. Правила:
- только CS:GO и CS2 (отбор в parse_full.keep); тренерство туда не попадает; академии и безымянные составы («ex-…», «?») убраны;
- команда меньше месяца не показывается; если дата неточная («2014-??») и месяц мог быть, команда остаётся с пометкой soft;
- порядок по датам, при неточных датах как на странице игрока; если неточен сам год, у игрока пометка why: такого не загадываем;
- старое и новое имя одной организации - одна команда (team_pages.json: куда ведёт название на Liquipedia, и RENAME)."""
import calendar,collections,datetime as dt,json,os,re
HERE=os.path.dirname(os.path.abspath(__file__)); J=lambda n:os.path.join(HERE,n)
import parse_full as pf
PAGES=json.load(open(J("team_pages.json"))) if os.path.exists(J("team_pages.json")) else {}
ACADEMY=re.compile(r"academy|youngster|junior|\bnxt\b|talent|\byoung\b|\bnext\b|prodig|rising|\bfuture|\byouth|school|\bU2?1\b|\.A$",re.I)
NONAME=re.compile(r"^\?|^ex[- ]|^tb[ad]$|^orgless|^looking|^free agent|^no (team|org)",re.I)
TRY=re.compile("trial|tryout",re.I); SUB=re.compile("stand|sub|backup",re.I); LOAN=re.compile("loan",re.I); BENCH=re.compile("inactive|bench",re.I)
def kind(s): return "loan" if LOAN.search(s) else "try" if TRY.search(s) else "sub" if SUB.search(s) else "bench" if BENCH.search(s) else "main"
RANK=["main","loan","sub","try","bench"]                                   # что писать, если в команде было по-разному
RENAME={}                                                                 # {страница: страница}, если на Liquipedia у одной организации их две
def day(s): y,m,d=map(int,s.split("-")); return dt.date(y,m,min(d,calendar.monthrange(y,m)[1]))
def month(a): y,m=(a.year,a.month+1) if a.month<12 else (a.year+1,1); return dt.date(y,m,min(a.day,calendar.monthrange(y,m)[1]))
clean=lambda t:re.sub(r"<[^>]+>","",t).strip()
def page(x): n=x.get("link") or x["t"]; p=PAGES.get(n) or clean(n); p=p[:1].upper()+p[1:]; return RENAME.get(p,p)
def exact(i):
    """{(команда, конец): [((начало от, до),(конец от, до))]}: насколько точны даты на странице"""
    kw=pf.templates(pf.clean(pf.P[i]["text"]),"Infobox player")[0][1]; out=collections.defaultdict(list)
    for pos,_ in pf.templates(kw.get("team_history",""),"TH"):
        if len(pos)<2: continue
        b=[pf.bounds(x) for x in re.split(r"\s*[—–]\s*|\s+-\s+",pos[0],maxsplit=1)]
        t=re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]",r"\1",pos[1]).strip(" '")
        if len(b)>1 and b[0] and b[1]: out[t,b[1][1]].append((b[0],b[1]))
    return out
def career(p):
    """-> (карточки, почему нельзя загадывать)"""
    ex=exact(p["id"]); why=[]; S=[]
    for x in p["teams"]:
        t=clean(x["t"])
        if NONAME.search(t) or ACADEMY.search(t): continue
        if not x.get("f") or not x.get("to"): why.append("нет дат: "+t); continue
        e=[b for b in ex.get((x["t"],x["to"]),[]) if max(b[0][0],pf.CUT)==max(x["f"],pf.CUT)]
        if not e: why.append("дата не читается: "+t); continue
        (a0,a1),(b0,b1)=e[0]; a0,a1,b0,b1=max(a0,pf.CUT),max(a1,pf.CUT),max(b0,pf.CUT),b1
        S.append(dict(k=page(x),t=t,f=day(a0),f1=day(a1),e0=day(b0),e=day(b1),s=kind(x.get("s","")),now=x["to"]==pf.TODAY))
    for _ in S:                                                              # порядок страницы; меняем местами, только если даты точно говорят обратное
        for i in range(len(S)-1):
            if S[i]["f"]>S[i+1]["f1"]: S[i],S[i+1]=S[i+1],S[i]
    C=[]
    def glue(L):
        out=[]
        for x in L:
            old=next((y for y in reversed(out) if y["k"]==x["k"]),None)
            if old and (old is out[-1] or (x["f"]-old["e"]).days<=31):        # подряд, или контракт не прерывался (внутри была аренда)
                gap=(x["f"]-old["e"]).days>183
                old["spans"]+=x["spans"] if gap else []
                if not gap: old["spans"][-1]=[old["spans"][-1][0],old["spans"][-1][1] if old["e"]>=x["e"] else x["spans"][-1][1]]
                if x["e"]>=old["e"]: old["t"]=x["t"]; old["e"],old["e0"]=x["e"],x["e0"]
                old["parts"]+=x["parts"]; old["now"]|=x["now"]
            else: out.append(x)
        return out
    C=glue([dict(x,spans=[[(x["f"],x["f1"]),(x["e0"],x["e"])]],parts=[(x["s"],x["f"],x["e"])]) for x in S])
    keep=[]
    for x in C:
        hi=max(b[1] for _,b in x["spans"])>=month(min(a[0] for a,_ in x["spans"])); lo=any(b[0]>=month(a[1]) for a,b in x["spans"])
        x["soft"]=hi and not lo                                               # из-за неточной даты непонятно, был ли месяц: показываем, раз команда есть на странице
        if hi: keep.append(x)
    C=glue(keep)
    for x in C:
        if any(a[0].year!=a[1].year or b[0].year!=b[1].year for a,b in x["spans"]): why.append("год неточный: "+x["t"])
        x["y"]=[[a[0].year,None if x["now"] and (a,b)==tuple(x["spans"][-1]) else b[1].year] for a,b in x["spans"]]
        x["st"]=min((s for s,_,_ in x["parts"]),key=RANK.index); L=sorted(x["parts"],key=lambda z:(z[2],z[1]))
        x["bench"]=None
        for s,a,_ in reversed(L):
            if s!="bench": break
            x["bench"]=a.year
        if x["st"]=="bench": x["bench"]=None
    return C,why
def years(x): return ", ".join(str(a) if a==b else f"{a}-{b or '…'}" for a,b in x["y"])
WORD={"main":"","loan":"аренда","sub":"замена","try":"проба","bench":"запас"}
def line(x): return f"{x['t']} {years(x)}"+(f" ({WORD[x['st']]})" if WORD[x["st"]] else "")+(f" [запас с {x['bench']}]" if x["bench"] else "")
def full(): return {p["id"]:p for p in json.load(open(J("players_full.json")))["players"]}
COUNT=180                                                                 # сколько игроков загадываем
GAP=10                                                                    # не ближе стольких дней к тому же игроку в «Кто в дыму?»
def arrange(ids,smoke):
    """порядок по дням: случайный, но ни один игрок не попадает рядом со своим днём в «Кто в дыму?»"""
    import random
    n=len(ids); at={x:k for k,x in enumerate(smoke)}; R=random.Random(2027); o=list(ids); R.shuffle(o)
    near=lambda k,x:x in at and len(smoke)==n and min((k-at[x])%n,(at[x]-k)%n)<GAP
    while True:
        bad=[k for k in range(n) if near(k,o[k])]
        if not bad: return o
        k,j=bad[0],R.randrange(n)
        if not near(k,o[j]) and not near(j,o[k]): o[k],o[j]=o[j],o[k]
def build(P,canon,name):
    """-> transfers.json. order: номера загаданных; c: карьеры («команда,статус,годы;…», годы «15-18+20-»); fit: [игрок, сколько первых карточек у него такие же]"""
    ids={p["full"]["id"]:i for i,p in enumerate(P)}; F=full(); R={i:career(F[i]) for i in ids}
    F_=J("transfers_order.json"); order=json.load(open(F_)) if os.path.exists(F_) else []; ok=lambda i:not R[i][1] and 3<=len(R[i][0])<=10
    if not order:
        top=sorted((i for i in ids if ok(i) and P[ids[i]].get("inq")),key=lambda i:(-P[ids[i]]["f"],P[ids[i]]["nick"]))[:COUNT]
        order=arrange(top,json.load(open(J("smoke_order.json")))); json.dump(order,open(F_,"w"))
    assert len(set(order))==len(order) and all(ok(i) for i in order),[P[ids[i]]["nick"] for i in order if not ok(i)]
    T=[]; at={}
    def tm(x):
        t=re.sub(r"\s*\([^)]*team\)","",x["t"].replace("_"," ")); n=name(canon(x["t"]),t)
        if n not in at: at[n]=len(T); T.append(n)
        return at[n]
    ys=lambda x:"+".join(str(a%100) if a==b else f"{a%100}-{b%100 if b else ''}" for a,b in x["y"])
    key={i:[(x["k"],ys(x)) for x in R[i][0]] for i in ids}; first=collections.defaultdict(list); fit=[]
    for i in ids:
        if key[i]: first[key[i][0]].append(i)
    for i in order:
        f=[]
        for j in first[key[i][0]]:
            if j==i: continue
            k=0
            while k<min(len(key[i]),len(key[j])) and key[i][k]==key[j][k]: k+=1
            f+=[ids[j],k if k<len(key[i]) or len(key[j])==k else k-1]          # полная длина только у полностью одинаковой карьеры
        fit.append(f)
    D=dict(teams=T,order=order,c=[";".join(f"{tm(x)},{RANK.index(x['st'])},{ys(x)}" for x in R[i][0]) for i in order],fit=fit)
    json.dump(D,open(J("transfers.json"),"w"),ensure_ascii=False,separators=(",",":")); return D,R
