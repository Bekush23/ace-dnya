"""Минимальный разбор шаблонов: {{Имя|позиционный|ключ=значение}} с учётом вложенности."""
import re
def clean(s): return re.sub(r"<!--.*?-->","",s,flags=re.S)
def templates(s,name):
    """все шаблоны с таким именем (без учёта регистра): [(позиционные, именованные)]"""
    out=[]
    for m in re.finditer(r"\{\{\s*"+name+r"\s*(?=[|}\n])",s,re.I):
        d=0;i=m.start();j=None
        while i<len(s):
            t=s[i:i+2]
            if t in("{{","[["): d+=1;i+=2;continue
            if t in("}}","]]"):
                d-=1;i+=2
                if d==0: j=i;break
                continue
            i+=1
        if j is None: continue
        out.append(split(s[m.end():j-2]))
    return out
def split(b):
    parts=[];d=0;cur=[];i=0
    while i<len(b):
        t=b[i:i+2]
        if t in("{{","[["): d+=1;cur.append(t);i+=2;continue
        if t in("}}","]]"): d-=1;cur.append(t);i+=2;continue
        if b[i]=="|" and d==0: parts.append("".join(cur));cur=[]
        else: cur.append(b[i])
        i+=1
    parts.append("".join(cur)); pos=[];kw={}
    for x in parts[1:]:
        m=re.match(r"\s*([\w ]+?)\s*=(.*)",x,re.S)
        if m: kw[m[1]]=m[2].strip()
        else: pos.append(x.strip())
    return pos,kw
