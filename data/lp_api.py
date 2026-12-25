"""Загрузка из официального API Liquipedia: один поток, пауза 10 с, каждый ответ сразу в data/raw.
Повторный запуск берёт готовое из кэша. 429: ждём 10 минут, одна попытка, снова 429 - остановка."""
import gzip,hashlib,json,os,sys,time,urllib.error,urllib.parse,urllib.request
from lp import UA
API="https://liquipedia.net/counterstrike/api.php"
RAW=os.path.join(os.path.dirname(os.path.abspath(__file__)),"raw"); STAMP=os.path.join(RAW,".last_request")
PAUSE=10
def _open(url):
    if os.path.exists(STAMP): time.sleep(max(0,min(PAUSE,PAUSE-(time.time()-os.path.getmtime(STAMP)))))  # пауза действует и между запусками
    open(STAMP,"w").close()
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":UA,"Accept-Encoding":"gzip"}),timeout=90) as d:
            b=d.read(); return gzip.decompress(b) if d.headers.get("Content-Encoding")=="gzip" else b
    finally: os.utime(STAMP)
def api(**q):
    q=dict(q,action="query",format="json",formatversion="2"); s=urllib.parse.urlencode(sorted(q.items()))
    f=os.path.join(RAW,"api-"+hashlib.md5(s.encode()).hexdigest()+".json")
    if os.path.exists(f): return json.load(open(f))["r"]
    try: b=_open(API+"?"+s)
    except urllib.error.HTTPError as e:
        if e.code!=429: raise
        print("429: жду 10 минут",flush=True); time.sleep(600)
        try: b=_open(API+"?"+s)
        except urllib.error.HTTPError as e2: sys.exit(f"Повторная ошибка {e2.code}, остановка")
    r=json.loads(b)
    if "error" in r: sys.exit(f"Ошибка API: {r['error']}")
    with open(f+".tmp","w") as o: json.dump({"q":q,"r":r},o,ensure_ascii=False)
    os.replace(f+".tmp",f); return r
def texts(titles):
    """Тексты до 50 страниц одним запросом: {заголовок: (pageid, текст)}; длинный ответ дочитывается через continue"""
    assert len(titles)<=50; out={}; c={}
    while True:
        r=api(prop="revisions",rvprop="content",rvslots="main",redirects="1",titles="|".join(titles),**c)
        for p in r["query"].get("pages",[]):
            if p.get("revisions"): out[p["title"]]=(p["pageid"],p["revisions"][0]["slots"]["main"]["content"])
        c=r.get("continue")
        if not c: return out
