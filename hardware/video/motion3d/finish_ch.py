# Labels, captions, voice for any chapter.  Run in the motion3d folder.
# finish_ch.py chNN test OUT STEP:T ... | make STEP ... | join OUT.mp4      Chapter text lives in chNN/labels.py
import json,os,subprocess,sys,re,importlib.util
from PIL import Image,ImageDraw,ImageFont
CH=sys.argv[1]; FPS=30; SCL=json.load(open(f'{CH}/script.json',encoding='utf8')); SC={s['id']:s for s in SCL}
B=lambda s:ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',int(s)); R=lambda s:ImageFont.truetype('C:/Windows/Fonts/seguisb.ttf',int(s))
GREEN=(62,190,96); RED=(235,64,52); YEL=(255,205,60); WHT=(255,255,255); IMG='../../../comic/public/img/'
HOME=IMG+'p09_x58.jpeg'; TAPE=IMG+'manual/tape_screen.jpeg'; FLEX=IMG+'manual/feeder_screen.jpeg'
fade=lambda t,a,b,d=.15:max(0,min(1,(t-a)/d,(b-t)/d))
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def pill(d,x,y,s,col,al,f=None,anchor='l'):
    f=f or B(44); w=d.textlength(s,font=f)+44; h=f.size+26; x=x-w if anchor=='r' else x-w/2 if anchor=='m' else x; x=max(24,min(1896-w,x)); y=max(24+h/2,min(1056-h/2,y))      # never off the edge
    d.rounded_rectangle([x,y-h/2,x+w,y+h/2],14,fill=(14,16,20,int(215*al))); d.rounded_rectangle([x,y-h/2,x+9,y+h/2],4,fill=(*col,int(255*al))); d.text((x+25,y),s,font=f,fill=(255,255,255,int(255*al)),anchor='lm'); return x,w,h
NUM=[(r'nineteen point six','19.6'),(r'nought point four','0.4'),(r'two, zero, two, two','2 0 2 2'),(r'[Nn]ozzle one','nozzle 1'),(r'nozzle two','nozzle 2'),(r'slot one, two or three','slot 1, 2 or 3'),(r'air valve one','air valve 1'),(r'air valve two','air valve 2'),(r'([Hh])ead one',r'\1ead 1'),(r'([Hh])ead two',r'\1ead 2'),
     (r'L E D','LED'),(r'Y Y one, bottom, first','YY1_BOTTOM_1ST'),(r'C N one hundred','CN100'),(r'C N one forty','CN140'),(r'S A C three oh five','SAC305'),(r'Y Y one, top','YY1_TOP'),(r'\bH L one','HL1'),(r'\bH L two','HL2'),(r'\bT L one','TL1'),(r'\bT L two','TL2'),(r'\bJ one\b','J1'),(r'\bB minus','B\u2212'),(r'\bB plus','B+'),(r'\bU S B','USB'),(r'\bO K\b','OK')]
class Step:
    def __init__(s,i):
        s.i=i; s.text=SC[i]['text']; s.w=json.load(open(f'{CH}/{i}.words.json')); s.dur=s.w[-1][0]+s.w[-1][1]+1.2; s.n=int(round(s.dur*FPS)); s.tr=None; s.cuts=[0]; p=f'{CH}/{i}.track.json'
        if os.path.exists(p): j=json.load(open(p)); s.tr=j['f']; s.n=j['end']; s.cuts=j['cuts']
        s.cap=s.captions(); s.lab=getattr(L,i)(s) if hasattr(L,i) else {}
    def W(s,w,n=1):
        for t,d,x in s.w:
            if x.lower().strip('.,')==w:
                n-=1
                if n==0: return t
        raise SystemExit(f'{s.i}: word not spoken: {w}')
    def captions(s):
        out=[]; k=0; flat=[(t,d) for t,d,x in s.w for _ in re.findall(r"[\w']+",x)]; raw=re.findall(r'[^.]+\.',s.text)
        for a in raw:
            n=len(re.findall(r"[\w']+",a)); ws=flat[k:k+n]; k+=n; x=a.strip()
            for p,q in NUM: x=re.sub(p,q,x)
            out.append([ws[0][0],ws[-1][0]+ws[-1][1],x])
        assert k==len(flat),(s.i,k,len(flat))
        for q in range(len(out)): out[q][1]=min(out[q][1]+.5,out[q+1][0]-.05 if q+1<len(out) else 1e9)
        return out
cache={}
def photo(p):
    if p not in cache:
        im=Image.open(p).convert('RGB')
        if '/g_' in p and p.endswith('.jpg'): im=im.crop((3,4,int(im.width*.983),int(im.height*.972)))
        cache[p]=im
    return cache[p]
def marks_on(d,x0,y0,bw,bh,marks,t,t1,lw,pills=True):
    for i,(a,b,lab,*c) in enumerate(marks):
        e=marks[i+1][0] if i+1<len(marks) else t1+1; al=fade(t,a-.1,e-.1); col=c[0] if c else YEL
        if al<=0: continue
        if b: q=[x0+b[0]*bw,y0+b[1]*bh,x0+b[2]*bw,y0+b[3]*bh]; m=lw+lw*3*(1-ease((t-a)/.35)); d.rounded_rectangle([q[0]-m,q[1]-m,q[2]+m,q[3]+m],lw*2,outline=(*YEL,int(255*al)),width=lw)
        if pills and lab: pill(d,70,90,lab,col,al)
def screen(s,t,segs):
    k=max(i for i,g in enumerate(segs) if g[0]<=t); t0,p,marks=segs[k][:3]; crop=segs[k][3] if len(segs[k])>3 else None; t1=segs[k+1][0] if k+1<len(segs) else s.dur; im=photo(p)
    if crop: im=im.crop([int(c*(im.width,im.height)[q%2]) for q,c in enumerate(crop)])
    W,H=im.size; z=1+.05*ease((t-t0)/(t1-t0)); bw=1340*z; bh=bw*H/W
    if bh>790*z: bh=790*z; bw=bh*W/H
    fr=Image.new('RGB',(1920,1080),(24,28,34)); x0,y0=960-bw/2,535-bh/2; fr.paste(im.resize((int(bw),int(bh)),Image.LANCZOS),(int(x0),int(y0))); ov=Image.new('RGBA',(1920,1080)); d=ImageDraw.Draw(ov); marks_on(d,x0,y0,bw,bh,marks,t,t1,8)
    d.text((1890,1052),'Real NeoDen YY1 screen. Your numbers will differ.',font=R(24),fill=(255,255,255,190),anchor='rm',stroke_width=1,stroke_fill=(0,0,0,150)); return Image.alpha_composite(fr.convert('RGBA'),ov)
def camshot(s,f): return any(a<=f/FPS<b for a,b,*_ in s.lab.get('cross',[]))
def overlay(s,f):
    t=f/FPS; im=Image.new('RGBA',(1920,1080)); d=ImageDraw.Draw(im); k=s.tr[str(f)] if s.tr else {}
    for a,b,g in s.lab.get('cross',[]):                       # camera view: white cross, green once centred at time g
        if a<=t<b: c=(*(GREEN if t>=g else WHT),255); d.line([0,540,1920,540],fill=c,width=3); d.line([960,0,960,1080],fill=c,width=3); d.ellipse([900,480,1020,600],outline=c,width=3)
    for a,b,p,marks,*pos in s.lab.get('inset',[]):            # real screen in the corner, pressed button outlined
        al=fade(t,a,b,.12)
        if al>0:
            q=photo(p); w=pos[0][2] if pos else 700; h=int(w*q.height/q.width); x,y=(pos[0][0],pos[0][1]) if pos else (1920-w-40,96); g=q.resize((w,h),Image.LANCZOS).convert('RGBA'); g.putalpha(int(255*al))
            d.rounded_rectangle([x-8,y-8,x+w+8,y+h+8],12,fill=(14,16,20,int(235*al))); im.paste(g,(x,y),g); d=ImageDraw.Draw(im); marks_on(d,x,y,w,h,marks,t,b,6,False); d.text((x+w,y+h+24),'Real screen',font=R(22),fill=(255,255,255,int(190*al)),anchor='rm',stroke_width=1,stroke_fill=(0,0,0,150))
    for a,b,n,txt,dx,dy,*c in s.lab.get('ptr',[]):            # label tied to a moving point
        al=fade(t,a,b)
        if al>0 and n in k:
            x,y=k[n]; col=c[0] if c else YEL; X,Y=x+dx,y+dy; d.line([x,y,X,Y],fill=(*col,int(255*al)),width=5); d.ellipse([x-9,y-9,x+9,y+9],fill=(*col,int(255*al)),outline=(14,16,20,int(255*al)),width=3); pill(d,X,Y,txt,col,al,B(40),'l' if dx>0 else 'r' if dx<0 else 'm')
    for a,b,n,m,txt,*c in s.lab.get('dim',[]):                # double arrow between two tracked points
        al=fade(t,a,b)
        if al>0 and n in k and m in k:
            (x0,y0),(x1,y1)=k[n],k[m]; col=(*(c[0] if c else YEL),int(255*al)); d.line([x0,y0,x1,y1],fill=col,width=5); ln=max(1,((x1-x0)**2+(y1-y0)**2)**.5); ux,uy=(x1-x0)/ln,(y1-y0)/ln
            for x,y,sg in ((x0,y0,1),(x1,y1,-1)): d.polygon([(x,y),(x+sg*ux*22-uy*10,y+sg*uy*22+ux*10),(x+sg*ux*22+uy*10,y+sg*uy*22-ux*10)],fill=col)
            if txt: pill(d,(x0+x1)/2,(y0+y1)/2+(c[1] if len(c)>1 else 60),txt,c[0] if c else YEL,al,B(38),'m')
    for a0,b0,x,c in s.lab.get('lab',[]):
        a=fade(t,a0,b0)
        if a>0: pill(d,70,90,x,c,a)
    if s.tr: d.text((1890,40),'What the camera sees (illustration)' if camshot(s,f) else '3D illustration, not to exact scale',font=R(24),fill=(255,255,255,190),anchor='rm',stroke_width=1,stroke_fill=(0,0,0,150))
    return im
def caption(im,s,t):
    d0=Image.new('RGBA',im.size); d=ImageDraw.Draw(d0); fo=R(42)
    for a0,b0,x in s.cap:
        a=fade(t,a0-.05,b0,.08)
        if a<=0: continue
        q=[x]
        if d.textlength(x,font=fo)>1650: w=x.split(); m=min(range(1,len(w)),key=lambda q:abs(d.textlength(' '.join(w[:q]),font=fo)-d.textlength(' '.join(w[q:]),font=fo))); q=[' '.join(w[:m]),' '.join(w[m:])]
        w=max(d.textlength(z,font=fo) for z in q); h=54*len(q)+20; y=1032-h; d.rounded_rectangle([960-w/2-28,y,960+w/2+28,1032],12,fill=(14,16,20,int(210*a)))
        for z,l in enumerate(q): d.text((960,y+37+54*z),l,font=fo,fill=(255,255,255,int(255*a)),anchor='mm')
    return Image.alpha_composite(im,d0)
def title(im,s,t):                                          # chapter name over the first 3 seconds, on 3D and on real screens alike
    if s.i!=SCL[0]['id'] or t>=3.2 or not getattr(L,'TITLE',None): return im
    o=Image.new('RGBA',im.size); d=ImageDraw.Draw(o); a=fade(t,-1,3.1,.3); d.rectangle([0,150,1920,330],fill=(14,16,20,int(205*a))); d.rectangle([0,150,16,330],fill=(*YEL,int(255*a))); d.text((70,205),L.TITLE[0],font=B(38),fill=(*YEL,int(255*a)),anchor='lm'); d.text((70,272),L.TITLE[1],font=B(66),fill=(255,255,255,int(255*a)),anchor='lm')
    return Image.alpha_composite(im,o)
def frame(s,f):
    t=f/FPS; full=[g for g in s.lab.get('full',[]) if g[0]<=t<g[1]]
    if full: im=screen(s,t,full[0][2])
    else: im=Image.alpha_composite(Image.open(f'{CH}/frames/{s.i}/{f:04d}.jpg').convert('RGBA'),overlay(s,f))
    return caption(title(im,s,t),s,t).convert('RGB')
def make(i):
    s=Step(i); os.makedirs(f'{CH}/steps',exist_ok=True); D=s.n/FPS
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-i',f'{CH}/{i}.mp3','-filter_complex',f'[1:a]aresample=48000,loudnorm=I=-16:TP=-1.5,aresample=48000,apad=whole_dur={D}[a]','-map','0:v','-map','[a]','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-video_track_timescale','15360','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-t',str(D),f'{CH}/steps/{i}.mp4'],stdin=subprocess.PIPE)
    for f in range(s.n): p.stdin.write(frame(s,f).tobytes())
    p.stdin.close(); assert p.wait()==0; print(i,round(D,2),flush=True)
_s=importlib.util.spec_from_file_location('labels',f'{CH}/labels.py'); L=importlib.util.module_from_spec(_s)
for _k in ('GREEN','RED','YEL','WHT','HOME','TAPE','FLEX','IMG'): setattr(L,_k,globals()[_k])
_s.loader.exec_module(L)
if __name__=='__main__':
    if sys.argv[2]=='test':
        os.makedirs(sys.argv[3],exist_ok=True)
        for a in sys.argv[4:]: i,t=a.split(':'); s=Step(i); frame(s,min(s.n-1,int(float(t)*FPS))).save(f'{sys.argv[3]}/{i}_{float(t):05.1f}.jpg',quality=90)
    elif sys.argv[2]=='make': [make(i) for i in sys.argv[3:]]
    else:
        open(f'{CH}/join.txt','w').write('\n'.join(f"file 'steps/{i}.mp4'" for i in SC)); subprocess.check_call(['ffmpeg','-v','error','-n','-f','concat','-safe','0','-i',f'{CH}/join.txt','-c','copy','-movflags','+faststart',sys.argv[3]])
