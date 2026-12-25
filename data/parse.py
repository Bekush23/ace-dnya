import re,json,collections
from lp import get
x=get(["Majors","Majors/Player Statistics","Majors/Player Database","Majors/Team Statistics","Template:Majors Navbox"])["pages"]["Majors/Player Database"]
P={};heads=collections.Counter()
for sec in re.split(r"\{\{MajorsPlayerDBTable",x)[1:]:
    kv={}
    for m in re.finditer(r"\|\s*(\w+)\s*=([^\n]*)",sec):
        kv.setdefault(m[1],m[2].strip())
    c=kv.get("text"); heads[c]+=1
    for k in list(kv):
        m=re.fullmatch(r"p(\d+)",k)
        if not m or not kv[k]: continue
        i=m[1]; ev=[]
        for n in range(1,60):
            e=kv.get(f"p{i}event{n}")
            if not e: continue
            l=re.search(r"\[\[([^|\]]+)\|?([^\]]*)\]\]",e)
            ev.append(dict(e=(l[1].replace("_"," ") if l else e),n=(l[2].strip() if l else e),pl=kv.get(f"p{i}event{n}place",""),t=kv.get(f"p{i}event{n}team",""),d=kv.get(f"p{i}event{n}date","")))
        key=(kv[k],kv.get(f"p{i}link",""),kv.get(f"p{i}flag",""))
        P.setdefault(key,dict(nick=kv[k],link=key[1],flag=key[2],country=c,ev=[]))["ev"]+=ev
P=list(P.values())
if __name__=="__main__":
    json.dump(P,open("players_raw.json","w"),ensure_ascii=False)
    print(len(P),"players",len(heads),"countries"); print(heads.most_common(100))
    E=collections.defaultdict(lambda:[0,collections.Counter(),""])
    for p in P:
        for e in p["ev"]: E[(e["d"],e["e"])][0]+=1; E[(e["d"],e["e"])][1][e["pl"]]+=1
    for k,v in sorted(E.items()): print(k,v[0],dict(v[1]))
    print(collections.Counter(e["t"] for p in P for e in p["ev"]).most_common(400))
    print("dups",[n for n,c in collections.Counter(p["nick"].lower() for p in P).items() if c>1])
    print("noev",[p["nick"] for p in P if not p["ev"]])
