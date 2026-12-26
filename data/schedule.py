"""Порядок дней в «Кто в дыму?» и «Трансферах»: python3 build_db.py --replan. Прошедшие дни и сегодня берутся из past.json и не меняются.
Дальше: STARS дней только самые известные, потом остальные вперемешку. Один и тот же игрок в двух режимах стоит не ближе GAP дней."""
import json,os,random
HERE=os.path.dirname(os.path.abspath(__file__)); J=lambda n:os.path.join(HERE,n)
COUNT=100                                                 # сколько игроков загадывают «Трансферы»
STARS=14                                                  # столько следующих дней подряд только звёзды
GAP=10; LONG=3                                            # GAP: в первом круге; LONG: в следующих (круги разной длины, 100 и 180 дней)
def plan(fame,ok):
    """fame: {номер игрока: известность}; ok(номер): карьера годится для «Трансферов»"""
    past=json.load(open(J("past.json"))); n=len(past["trans"]); S0=json.load(open(J("smoke_order.json"))); T0=json.load(open(J("transfers_order.json")))
    by=lambda L:sorted(L,key=lambda i:(-fame[i],i)); t=past["trans"]+by(i for i in T0 if ok(i) and i not in past["trans"])[:COUNT-n]
    R=random.Random(2028); near=set(past["smoke"]+past["trans"])
    ts=[i for i in by(t[n:]) if i not in near][:STARS]; ss=[i for i in by(S0) if i not in near and i not in ts][:STARS]
    R.shuffle(ts); R.shuffle(ss); rt=[i for i in t[n:] if i not in ts]; rs=[i for i in S0 if i not in ss and i not in past["smoke"]]; R.shuffle(rt); R.shuffle(rs)
    T=past["trans"]+ts+rt; S=past["smoke"]+ss+rs; assert len(T)==COUNT and len(S)==len(S0) and len(set(T))==len(T) and set(S)==set(S0); at={x:k for k,x in enumerate(S)}
    def bad(k,x):
        """игрок x в день k «Трансферов» стоит слишком близко к своему дню в «Дыме»"""
        return x in at and any(abs(k+a*len(T)-at[x]-b*len(S))<(GAP if a==b==0 else LONG) for a in range(-1,10) for b in range(-1,6))
    lo=n+STARS
    for _ in range(200000):
        w=[k for k in range(n,len(T)) if bad(k,T[k])]
        if not w: break
        k=w[0] if w[0]>=lo else R.choice([q for q in range(n,lo) if q==w[0]]); a,b=(lo,len(T)) if k>=lo else (n,lo); j=R.randrange(a,b)
        if bad(k,T[j])+bad(j,T[k])<=1: T[k],T[j]=T[j],T[k]
    assert not w,w
    json.dump(S,open(J("smoke_order.json"),"w")); json.dump(T,open(J("transfers_order.json"),"w"))
