"""Загрузка страниц игроков и S-tier турниров в data/raw. Прерванный запуск продолжает с места."""
from lp_api import api
def members(cat):
    out=[]; c={}
    while True:
        r=api(list="categorymembers",cmtitle="Category:"+cat,cmlimit="500",cmprop="ids|title",cmnamespace="0",cmtype="page",**c)
        out+=[m["title"] for m in r["query"]["categorymembers"]]; c=r.get("continue")
        if not c: return out
def pages(titles,log=False):
    """{pageid: {title, text, redirects}}; redirects - какие названия ведут на страницу"""
    out={}
    for k in range(0,len(titles),50):
        c={}
        while True:
            r=api(prop="revisions|redirects",rvprop="content",rvslots="main",rdprop="title",rdlimit="500",rdnamespace="0",titles="|".join(titles[k:k+50]),**c)
            for p in r["query"].get("pages",[]):
                if "pageid" not in p: continue
                o=out.setdefault(p["pageid"],dict(title=p["title"],text="",redirects=[]))
                if p.get("revisions"): o["text"]=p["revisions"][0]["slots"]["main"]["content"]
                o["redirects"]+=[x["title"] for x in p.get("redirects",[])]
            c=r.get("continue")
            if not c: break
        if log: print(min(k+50,len(titles)),"/",len(titles),flush=True)
    return out
def load(log=False):
    T=members("S-Tier Tournaments"); P=members("Players")
    if log: print("турниров",len(T),"игроков",len(P),flush=True)
    return pages(T,log),pages(P,log)
if __name__=="__main__":
    t,p=load(True); print("готово",len(t),len(p),"пустых",sum(not x["text"] for x in [*t.values(),*p.values()]))
