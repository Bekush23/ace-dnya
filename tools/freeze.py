"""Запоминает, что было загадано в уже прошедшие дни и сегодня, чтобы новая база их не сдвинула: data/past.json.
Берёт опубликованную версию (origin/main), а не рабочую. Запускать перед любой правкой списков и заданий:
  python3 tools/freeze.py && cd data && python3 build_db.py && cd .. && python3 build.py
Новый порядок дней в «Дыме» и «Трансферах» составляется только по просьбе: python3 build_db.py --replan"""
import json,pathlib,subprocess,sys,tempfile
R=pathlib.Path(__file__).resolve().parent.parent; REF=sys.argv[1] if len(sys.argv)>1 else "origin/main"
subprocess.run(["git","fetch","-q","origin","main"],cwd=R,check=True)
show=lambda f:subprocess.run(["git","show",f"{REF}:{f}"],cwd=R,capture_output=True)
JS="""const C=require('./src/core.js'),fs=require('fs'),J=f=>JSON.parse(fs.readFileSync('data/'+f)),D=J('db.json'),n=C.dayIndex(Date.now()),days=Array.from({length:n},(_,i)=>i+1);
const o=f=>{const x=J(f).order;return days.map(d=>x[(d-1)%x.length])};
console.log(JSON.stringify({ace:days.map(d=>C.dailySet.length>2?C.dailySet(d,D.prompts,D.past):C.dailySet(d,D.prompts)),smoke:o('smoke.json'),trans:o('transfers.json')}))"""
with tempfile.TemporaryDirectory() as t:
    t=pathlib.Path(t)
    for f in ("src/core.js","src/i18n.js","src/theme.js","src/i18n/ru.json","src/i18n/en.json","data/db.json","data/smoke.json","data/transfers.json"):
        r=show(f); assert r.returncode==0,f; (t/f).parent.mkdir(parents=True,exist_ok=True); (t/f).write_bytes(r.stdout)
    x=json.loads(subprocess.run(["node","-e",JS],cwd=t,capture_output=True,text=True,check=True).stdout)
F=R/"data/past.json"; old=json.loads(F.read_text()) if F.exists() else None
if old:
    for k in x: n=min(len(x[k]),len(old[k])); assert x[k][:n]==old[k][:n],f"прошлые дни не совпали: {k}"
F.write_text(json.dumps(x,separators=(",",":"))); print("заморожены дни 1 -",len(x["ace"]))
