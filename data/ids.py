"""Постоянные id заданий. Реестр prompt_ids.json: {id: ключ задания, например major_team:NAVI}.
Порядок и формулировки (templates.py) на id не влияют. Ключи шаблонов не переименовывать, строки из реестра не удалять: на них ссылаются сохранения и вызовы."""
import hashlib
def new(text,busy):
    n=int(hashlib.sha1(text.encode()).hexdigest(),16); A="0123456789abcdefghijklmnopqrstuvwxyz"
    while True:
        i="".join(A[n//36**k%36] for k in range(5))
        if i not in busy: return i
        n+=1
def assign(texts,reg):
    """-> id для каждого ключа; новые задания дописываются в reg"""
    by={t:i for i,t in reg.items()}; assert len(by)==len(reg),"в реестре два id на один ключ"
    for t in texts:
        if t not in by: by[t]=new(t,reg); reg[by[t]]=t
    gone=set(reg.values())-set(texts)
    if gone: print("нет в новой сборке (задания больше нет или переименован ключ):",*sorted(gone),sep="\n  ")
    return [by[t] for t in texts]
