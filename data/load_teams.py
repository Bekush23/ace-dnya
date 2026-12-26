"""Куда ведут названия команд на Liquipedia: {название из истории: страница команды}. Старое имя организации перенаправляет
на нынешнюю страницу, поэтому переименование не путается с переходом. Официальный API, пауза 10 с, ответы в data/raw."""
import json,os,sys
import lp_api
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"team_pages.json"); BAD=set("|[]{}<>#?")
def load(names):
    names=sorted(n for n in names if n and not set(n)&BAD and len(n)<80); out={}
    for k in range(0,len(names),50):
        q=lp_api.api(prop="info",redirects="1",titles="|".join(names[k:k+50]))["query"]
        norm={x["from"]:x["to"] for x in q.get("normalized",[])}; red={x["from"]:(x["to"],x.get("tofragment","")) for x in q.get("redirects",[])}; ok={p["title"] for p in q["pages"] if not p.get("missing") and not p.get("invalid")}
        for n in names[k:k+50]:
            t=norm.get(n,n); f=""; seen=set()
            while t in red and t not in seen: seen.add(t); t,f=red[t]
            if t in ok: out[n]=t+("#"+f if f else "")
        print(min(k+50,len(names)),"/",len(names),flush=True)
    return out
if __name__=="__main__":
    fame={p["id"]:p.get("f",0) for p in json.load(open("db.json"))["players"]}; top=set(sorted(fame,key=lambda i:-fame[i])[:int(sys.argv[1]) if len(sys.argv)>1 else 400])
    names={x.get("link") or x["t"] for p in json.load(open("players_full.json"))["players"] if p["id"] in top for x in p["teams"]}
    r=load(names); json.dump(r,open(OUT,"w"),ensure_ascii=False,indent=0,sort_keys=True); print("страниц",len(r),"из",len(names))
