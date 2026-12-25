# python check_labels.py chNN...   every label's words are spoken, none overlap, none too short
import sys,json,types
for c in sys.argv[1:]:
    g=dict(YEL=1,GREEN=2,RED=3,WHT=4,IMG='',HOME='',TAPE='',FLEX=''); exec(open(f'{c}/labels.py',encoding='utf8').read(),g); bad=n=0
    for q in json.load(open(f'{c}/script.json')):
        w=json.load(open(f"{c}/{q['id']}.words.json"))
        def W(x,k=1):
            for t,d,v in w:
                if v.lower().strip('.,')==x:
                    k-=1
                    if k==0: return t
            raise SystemExit(f"{c} {q['id']}: not spoken: {x}")
        if q['id'] not in g: print('no labels',q['id']); bad+=1; continue
        r=g[q['id']](types.SimpleNamespace(W=W,w=w,dur=w[-1][0]+w[-1][1]+1.2)); L=r.get('lab',[]); n+=len(L)
        for a,b in zip(L,L[1:]):
            if a[1]>b[0]+1e-6 or a[1]-a[0]<.6: bad+=1; print(c,q['id'],'overlap or short',a,b)
    print(c,'labels',n,'problems',bad)
