"""Дозагрузка игроков, которых нет в Category:Players (f0rest, NEO, dupreeh...): имена из составов S-tier и мейджоров."""
import json,os,sys
import lp_api
F=os.path.join(lp_api.RAW,"api-missing-titles.json")
def fetch(titles,log=False):
    out={}
    for k in range(0,len(titles),50):
        c={}
        while True:
            r=lp_api.api(prop="revisions|redirects",rvprop="content",rvslots="main",rdprop="title",rdlimit="500",rdnamespace="0",redirects="1",titles="|".join(titles[k:k+50]),**c)
            for p in r["query"].get("pages",[]):
                if "pageid" not in p or p.get("ns",0)!=0: continue
                o=out.setdefault(p["pageid"],dict(title=p["title"],text="",redirects=[]))
                if p.get("revisions"): o["text"]=p["revisions"][0]["slots"]["main"]["content"]
                o["redirects"]+=[x["title"] for x in p.get("redirects",[])]
            c=r.get("continue")
            if not c: break
        if log: print(min(k+50,len(titles)),"/",len(titles),flush=True)
    return out
def missing(log=False):
    return fetch(json.load(open(F)),log) if os.path.exists(F) else {}
if __name__=="__main__":
    if not os.path.exists(F):
        op=lp_api._open
        import parse_full as p
        lp_api._open=op; t=set()
        for ev in p.E_:
            for _,r in ev["cards"]:
                for n,l,f in r: t.add(p.key(l or n))
        for m in p.lost: t.add(p.key(m[1] or m[0]))
        t=sorted(x for x in t if x and x not in p.TITLE and x.lower() not in("tbd","tba","?") and not set(x)&set("|[]{}<>#") and len(x)<60)
        json.dump(t,open(F,"w"),ensure_ascii=False); print("всего названий",len(t),flush=True)
    if "-n" not in sys.argv: print("страниц",len(missing(True)))
