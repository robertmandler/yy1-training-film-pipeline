# Draws a face of the bare board from the gerbers (mask openings, silkscreen, drill holes). python boardface.py -> tex/board_top.png, and a bottom check picture
import re,math,sys
from PIL import Image,ImageDraw,ImageChops
G='../../gerbers/imu-plus-motor-driver-2'; S=130
e=open(G+'-edge_cuts.gbr').read(); X=[int(a)/1e6 for a in re.findall(r'X(-?\d+)',e)]; Y=[int(a)/1e6 for a in re.findall(r'Y(-?\d+)',e)]; x0,x1,y0,y1=min(X),max(X),min(Y),max(Y)
def parse(f):
    t=open(f).read(); mac={}; ap={}
    for m in re.finditer(r'%AM(\w+)\*\s*\n(.*?)%',t,re.S):
        n=[float(x) if re.match(r'^-?[\d.]+$',x) else 0 for x in re.sub(r'\s','',m.group(2)).split('$1')[0].split(',') if x]
        if n and n[0]==4: mac[m.group(1)]=[(n[3+2*i],n[4+2*i]) for i in range(int(n[2]))]
    for m in re.finditer(r'%ADD(\d+)(\w+),?([^*]*)\*%',t): ap[m.group(1)]=(m.group(2),[float(x) for x in re.split('X',m.group(3)) if x])
    cur=None; x=y=0; reg=False; pts=[]; out=[]
    for l in t.splitlines():
        if l.startswith('G36'): reg=True; pts=[]
        elif l.startswith('G37'):
            reg=False
            if len(pts)>2: out.append(('poly',pts))
        m=re.match(r'^D(\d+)\*$',l)
        if m and m.group(1) in ap: cur=ap[m.group(1)]
        m=re.match(r'^(?:G0?[123])?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I-?\d+)?(?:J-?\d+)?D0?([123])\*$',l)
        if m:
            nx=int(m.group(1))/1e6 if m.group(1) else x; ny=int(m.group(2))/1e6 if m.group(2) else y; d=m.group(3)
            if reg:
                if d=='2' and len(pts)>2: out.append(('poly',pts)); pts=[]
                pts=(pts if d=='1' else [])+[(nx,ny)]
            elif d=='1': out.append(('line',(x,y),(nx,ny),cur[1][0] if cur[1] else .1))
            elif d=='3':
                n,a=cur
                if n in mac: r=math.radians(a[0] if a else 0); p=[(px*math.cos(r)-py*math.sin(r),px*math.sin(r)+py*math.cos(r)) for px,py in mac[n]]
                elif n=='R': w,h=a[0]/2,a[1]/2; p=[(-w,-h),(w,-h),(w,h),(-w,h)]
                elif n=='C': p=[(a[0]/2*math.cos(k*math.pi/16),a[0]/2*math.sin(k*math.pi/16)) for k in range(32)]
                elif n=='O': w,h=a[0]/2,a[1]/2; q=min(w,h); p=[(math.copysign(w-q,math.cos(k*math.pi/16+.01))+q*math.cos(k*math.pi/16+.01),math.copysign(h-q,math.sin(k*math.pi/16+.01))+q*math.sin(k*math.pi/16+.01)) for k in range(32)]
                else: print('skipped aperture',n); p=[]
                if p: out.append(('poly',[(nx+u,ny+v) for u,v in p]))
            x,y=nx,ny
    return out
def drills():
    t=open(G+'.drl').read(); T={a:float(b) for a,b in re.findall(r'T(\d+)C([\d.]+)',t)}; c=None; o=[]
    for l in t.splitlines():
        m=re.match(r'^T(\d+)$',l); c=m.group(1) if m else c; m=re.match(r'^X(-?[\d.]+)Y(-?[\d.]+)',l)
        if m and c in T: o.append((float(m.group(1)),float(m.group(2)),T[c]))
    return o
def draw(sd):
    W,H=int((x1-x0)*S),int((y1-y0)*S); im=Image.new('RGB',(W,H),(29,93,58)); d=ImageDraw.Draw(im); P=lambda p:((p[0]-x0)*S,(y1-p[1])*S)
    for f,c in ((f'-{sd}_mask.gbr',(218,180,92)),(f'-{sd}_silks.gbr',(255,255,255))):
        for o in parse(G+f):
            if o[0]=='poly': d.polygon([P(p) for p in o[1]],fill=c)
            else: w=max(3,int(o[3]*S)); d.line([P(o[1]),P(o[2])],fill=c,width=w); [d.ellipse([a-w/2,b-w/2,a+w/2,b+w/2],fill=c) for a,b in (P(o[1]),P(o[2]))]
    for x,y,r in drills(): a,b=P((x,y)); r=r*S/2; d.ellipse([a-r,b-r,a+r,b+r],fill=(8,8,8))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if sd=='b' else im
if __name__=='__main__':
    t=draw('f'); t.save('tex/board_top.png'); b=draw('b'); ref=Image.open('tex/board_bottom.png').convert('RGB').resize(b.size)
    gold=lambda im: im.convert('RGB').split()[0].point(lambda v:255 if v>150 else 0)
    def diff(a,b_): h=ImageChops.difference(gold(a),gold(b_)).histogram(); return 100*h[255]/sum(h)
    print('bottom against the trusted picture, percent of pixels different: %.2f'%diff(b,ref)); print('control, same picture left-right flipped: %.2f'%diff(b.transpose(Image.FLIP_LEFT_RIGHT),ref)); 
    im=Image.new('RGB',(t.width*2+40,t.height)); im.paste(t,(0,0)); im.paste(b,(t.width+40,0)); im.resize((im.width//4,im.height//4)).save(sys.argv[1])
