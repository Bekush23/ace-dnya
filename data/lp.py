import urllib.request,urllib.parse,json,time,gzip,os,hashlib
UA="cs-daily-quiz/0.1 (hobby trivia project; github.com/bekush23)"
RAW=os.path.join(os.path.dirname(os.path.abspath(__file__)),"raw")
def get(titles):
    """official MediaWiki API, up to 50 titles per request, 1 request / 2.2 s, cached"""
    k=os.path.join(RAW,hashlib.md5("|".join(titles).encode()).hexdigest()+".json")
    if os.path.exists(k): return json.load(open(k))
    q=urllib.parse.urlencode(dict(action="query",prop="revisions",rvprop="content",rvslots="main",redirects=1,titles="|".join(titles),format="json"))
    r=urllib.request.Request("https://liquipedia.net/counterstrike/api.php?"+q,headers={"User-Agent":UA,"Accept-Encoding":"gzip"})
    d=urllib.request.urlopen(r,timeout=60); b=d.read()
    if d.headers.get("Content-Encoding")=="gzip": b=gzip.decompress(b)
    j=json.loads(b); time.sleep(5)
    out={"pages":{},"redir":{x["from"]:x["to"] for x in j["query"].get("redirects",[])},"norm":{x["from"]:x["to"] for x in j["query"].get("normalized",[])}}
    for p in j["query"]["pages"].values():
        out["pages"][p["title"]]=p["revisions"][0]["slots"]["main"]["*"] if "revisions" in p else None
    os.makedirs(RAW,exist_ok=True); json.dump(out,open(k,"w")); return out
