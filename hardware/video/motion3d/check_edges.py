# Every label box on every frame: does it run off the picture, or sit under the caption?   python check_edges.py chNN ...
import subprocess,sys,json,os
if len(sys.argv)>2:
    for c in sys.argv[1:]: subprocess.run([sys.executable,__file__,c])
    raise SystemExit
CH=sys.argv[1]; src=open('finish_ch.py',encoding='utf8').read(); G={'__name__':'x','__file__':'finish_ch.py'}; sys.argv=['x',CH,'none']; exec(compile(src,'finish_ch.py','exec'),G)
from PIL import Image,ImageDraw
d=ImageDraw.Draw(Image.new('RGBA',(8,8))); B=G['B']; bad={}; n=0
def box(X,Y,txt,size,an): w=d.textlength(txt,font=B(size))+44; h=size+26; x=X-w if an=='r' else X-w/2 if an=='m' else X; return x,Y-h/2,x+w,Y+h/2
for i in G['SC']:
    if not os.path.exists(f'{CH}/{i}.track.json'): continue
    s=G['Step'](i)
    for f in range(s.n):
        t=f/30
        if any(g[0]<=t<g[1] for g in s.lab.get('full',[])): continue
        k=s.tr.get(str(f),{}); cap=next((c[2] for c in s.cap if c[0]<=t<c[1]),None); L=[]
        for a,b,m,txt,dx,dy,*c in s.lab.get('ptr',[]):
            if a+.1<t<b-.1 and m in k: L.append((txt,box(k[m][0]+dx,k[m][1]+dy,txt,40,'l' if dx>0 else 'r' if dx<0 else 'm')))
        for a,b,m,q,txt,*c in s.lab.get('dim',[]):
            if txt and a+.1<t<b-.1 and m in k and q in k: L.append((txt,box((k[m][0]+k[q][0])/2,(k[m][1]+k[q][1])/2+(c[1] if len(c)>1 else 60),txt,38,'m')))
        H=[(x,box(70,90,x,44,'l')) for a0,b0,x,c in s.lab.get('lab',[]) if a0+.1<t<b0-.1]          # headings, top left
        for j,(u,p) in enumerate(L):
            for v,q in H+L[j+1:]:
                ox=min(p[2],q[2])-max(p[0],q[0]); oy=min(p[3],q[3])-max(p[1],q[1])
                if ox>4 and oy>4: bad.setdefault((i,u,'covered by or covering "'+v+'"'),[]).append(t)
        for txt,(x0,y0,x1,y1) in L:
            n+=1; r=[]
            if x0<0 or x1>1920 or y0<0 or y1>1080: r.append('off the edge')
            if cap:
                w=d.textlength(cap,font=G['R'](42)); two=w>1650
                if two: z=cap.split(); w=min(max(d.textlength(' '.join(z[:m]),font=G['R'](42)),d.textlength(' '.join(z[m:]),font=G['R'](42))) for m in range(1,len(z)))
                if x0<988+w/2 and x1>932-w/2 and y1>1032-(128 if two else 74): r.append('under the caption')
            for q in r: bad.setdefault((i,txt,q),[]).append(t)
print(CH,'label pictures measured',n,'| faults',len(bad))
for (i,t,q),v in bad.items(): print('  ',i,'|',t,'|',q,f'{v[0]:.1f} to {v[-1]:.1f} s, {len(v)} frames')
