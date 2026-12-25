# Do the source modules, each chapter's script.json and the recorded voice hold the same words?   python check_scripts.py
import json,os,re,importlib
def norm(x): return re.findall(r"[\w']+",x.lower())
def check(src,js,rec):
    F=[]; A={i:t for i,t in src}; B={q['id']:q['text'] or q.get('said','') for q in js}
    if [i for i,_ in src]!=[q['id'] for q in js]: F.append(f'steps differ: only in source {sorted(set(A)-set(B))}, only in script.json {sorted(set(B)-set(A))}')
    for i in A.keys()&B.keys():
        if A[i]!=B[i]: F.append(i+': words differ')
    for q in js:
        if q['text'] and norm(q['text'])!=norm(' '.join(rec(q['id']))): F.append(q['id']+': recorded words differ')
        if not q['text'] and not q.get('said'): F.append(q['id']+': no words written down')
    return F
def load():
    for m in ('scripts_1_5','scripts_6','scripts_7_9','scripts_10_13'):
        for c,v in importlib.import_module(m).C.items(): yield c,[(q['id'],q['text'] or q.get('said','')) for q in v] if isinstance(v,list) else [(x[0],x[3]) for x in v[1]]
bad=n=0
for c,src in load():
    js=json.load(open(f'{c}/script.json',encoding='utf8')); rec=lambda i:[x[2] for x in json.load(open(f'{c}/{i}.words.json'))]; f=check(src,js,rec); n+=len(js); bad+=len(f); print(c,len(js),'steps',f or 'same')
    if c=='ch03': ctl=[check(src[:1]+src[2:],js,rec),check([(src[0][0],src[0][1]+' extra')]+src[1:],js,rec)]
print('steps',n,'| faults',bad,'| wrong controls caught',sum(bool(x) for x in ctl),'of 2')
