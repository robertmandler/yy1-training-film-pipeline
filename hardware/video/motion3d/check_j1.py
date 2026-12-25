# Which way J1 faces, and which leg is plus, from the board files alone. python check_j1.py
import re,csv,math
import boardface as bf, numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
cxb,cyb=(bf.x0+bf.x1)/2,(bf.y0+bf.y1)/2
CPL={r[0].strip():(float(r[1][:-2]),float(r[2][:-2]),r[3],float(r[4])) for r in list(csv.reader(open('../../gerbers/pick_and_place.csv',encoding='utf-8-sig')))[1:]}
J=[(-1,3.98),(1,3.98)]                                               # J1 legs from board centre, seen from the top, from the drill file and mask
dr=[(x-cxb,y-cyb,d) for x,y,d in bf.drills()]; J=sorted([(x,y) for x,y,d in dr if abs(x)<1.3 and 3.5<y<4.5 and d>.6]); print('J1 holes, top view, mm from board centre',[(round(a,2),round(b,2)) for a,b in J])
silk=[o for o in bf.parse(bf.G+'-b_silks.gbr') if o[0]=='line']; pts=[(p[0]-cxb,p[1]-cyb) for o in silk for p in o[1:3] if abs(o[1][0]-o[2][0])>5.9 or (abs(o[1][1]-o[2][1])>5 and abs(abs(o[1][0]-cxb)-3)<.3)]
ys=[p[1] for p in pts if abs(p[0])<3.4]; print('J1 body outline y from %.2f to %.2f, legs at %.2f, back edge at %.2f: outline reaches %.2f toward the back and %.2f toward the front'%(min(ys),max(ys),J[0][1],bf.y1-cyb,max(ys)-J[0][1],J[0][1]-min(ys)))
S=60; W,H=int((bf.x1-bf.x0)*S)+2,int((bf.y1-bf.y0)*S)+2; P=lambda x,y:((x-bf.x0)*S,(bf.y1-y)*S); lab=[]
for f in ('f_cu','in1_cu','in2_cu','b_cu'):
    im=Image.new('1',(W,H)); d=ImageDraw.Draw(im)
    for o in bf.parse(bf.G+f'-{f}.gbr'):
        if o[0]=='poly': d.polygon([P(*p) for p in o[1]],fill=1)
        else:
            w=max(1,int(o[3]*S)); d.line([P(*o[1]),P(*o[2])],fill=1,width=w)
            for a,b in (P(*o[1]),P(*o[2])): d.ellipse([a-w/2,b-w/2,a+w/2,b+w/2],fill=1)
    lab.append(nd.label(np.asarray(im))[0])
par={}
def find(a):
    while par.setdefault(a,a)!=a: a=par[a]
    return a
def near(l,x,y,r):                                                   # copper islands touching a ring just outside a hole
    s=set()
    for k in range(48):
        a,b=P(x+r*math.cos(k*math.pi/24),y+r*math.sin(k*math.pi/24)); a,b=int(a),int(b)
        if 0<=a<W and 0<=b<H and lab[l][b,a]: s.add((l,lab[l][b,a]))
    return s
for x,y,d in bf.drills():
    s=[n for l in range(4) for n in near(l,x,y,d/2+.03)]
    for n in s[1:]: par[find(n)]=find(s[0])
def net(x,y,l): a,b=P(x+cxb,y+cyb); v=lab[l][int(b),int(a)]; return find((l,v)) if v else None
def hole(x,y): s=[n for l in range(4) for n in near(l,x+cxb,y+cyb,.55)]; return {find(n) for n in s}
gnd=[]; other=[]
for l in open(bf.G+'.d356'):
    m=re.search(r'^3[12]7(\S+).*X([+-]\d+)Y([+-]\d+)',l)
    if m and m.group(1)=='GND': gnd.append((int(m.group(2))*.00254,int(m.group(3))*.00254))
B={'B- (left, seen from the top)':(-3.08,3.63),'B+ (right, seen from the top)':(3.08,3.63)}
for k,(x,y) in B.items(): print(k,'net',net(x,y,0))
for (x,y) in J: print('J1 leg at x %.2f seen from the top, net'%x,hole(x,y))
# What the Rotation column means on the bottom side: seen from the bottom, 0 = the library drawing as it is, turning anticlockwise. Tested on parts whose direction is printed on the board.
def turn(v,a): a=math.radians(a); return (v[0]*math.cos(a)-v[1]*math.sin(a),v[0]*math.sin(a)+v[1]*math.cos(a))
tri={}
for o in silk:                                                       # diode symbol: its bar is the long upright line inside the body, on the cathode side
    (a,b),(c,d)=o[1],o[2]
    if abs(a-c)<.01 and .4<abs(b-d)<1.0: tri.setdefault(min(('D1','D2','D3','D4'),key=lambda n:math.hypot(a-cxb-CPL[n][0],(b+d)/2-cyb-CPL[n][1])),[]).append((a-cxb,(b+d)/2-cyb))
paste=[(sum(p[0] for p in o[1])/len(o[1])-cxb,sum(p[1] for p in o[1])/len(o[1])-cyb) for o in bf.parse(bf.G+'-b_paste.gbr') if o[0]=='poly']; ok=bad=0
for n in ('Q1','Q2','Q3','Q4'):                                      # library SOT-23: single leg to the right at 0
    x,y,_,r=CPL[n]; near3=sorted(paste,key=lambda p:math.hypot(p[0]-x,p[1]-y))[:3]; one=[p for p in near3 if all(abs(p[1]-q[1])>.5 for q in near3 if q!=p)][0]; seen=(-(one[0]-x),one[1]-y); w=turn((1,0),r); v=turn((-1,0),r)
    good=seen[0]*w[0]+seen[1]*w[1]>.8; wrong=seen[0]*v[0]+seen[1]*v[1]>.8; ok+=good; bad+=wrong; print(n,'rotation',r,'single leg, seen from the bottom, at (%.2f, %.2f)'%seen,'agrees' if good else 'DISAGREES')
print('transistors that agree',ok,'of 4; control, column read 180 degrees out:',bad,'of 4')
m=turn((0,-1),CPL['J1'][3]); print('J1 rotation',CPL['J1'][3],'-> open end (library drawing: down at 0) points',('to the BACK edge' if m[1]>.9 else 'to the FRONT edge'))
# Partial cross-check of the polarity (same copper trace, so not independent): the netlist names its ground points. They must sit on the same copper as the minus leg, and never on the plus leg's.
LEG=[hole(*J[0]),hole(*J[1])]; names={}
for l in open(bf.G+'.d356'):
    m=re.search(r'^(3[12]7)(.{14}).*?X([+-]\d+)Y([+-]\d+)',l)
    if m and m.group(2).strip() not in ('N/C',''): names.setdefault(m.group(2).strip(),[]).append((int(m.group(3))*.00254+0,int(m.group(4))*.00254,l[:3]))
JP1=(-54818*.00254,41569*.00254); ox,oy=JP1[0]-J[0][0],JP1[1]-J[0][1]      # line the netlist up with the board on J1 pin 1
for n,q in sorted(names.items(),key=lambda t:-len(t[1])):
    c=[0,0,0]
    for x,y,k in q:
        h=set()
        for dl in range(4): h|={find(v) for v in near(dl,x-ox+cxb,y-oy+cyb,.18)}
        c[0]+=bool(h&LEG[0]); c[1]+=bool(h&LEG[1]); c[2]+=not h&(LEG[0]|LEG[1])
    print('net',n,'points',len(q),'| on the left leg copper',c[0],'| on the right leg copper',c[1],'| on neither',c[2])
for sd in ('f','b'):
    for i,(x,y) in enumerate(J):
        a=[o[1] for o in bf.parse(bf.G+f'-{sd}_mask.gbr') if o[0]=='poly' and math.hypot(sum(p[0] for p in o[1])/len(o[1])-cxb-x,sum(p[1] for p in o[1])/len(o[1])-cyb-y)<.2]
        for p in a:
            w=max(q[0] for q in p)-min(q[0] for q in p); h=max(q[1] for q in p)-min(q[1] for q in p); ar=abs(sum(p[k-1][0]*p[k][1]-p[k][0]*p[k-1][1] for k in range(len(p))))/2; print('side',sd,'leg',('left' if i==0 else 'right'),'(top view) pad %.2f x %.2f, fills %.0f%% of its box'%(w,h,100*ar/w/h))
print('hole sizes',[(round(x,2),d) for x,y,d in dr if abs(x)<1.3 and 3.5<y<4.5 and d>.6])
