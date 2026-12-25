# Reel side of the machine, left front. exec() after extras.py. Read from the manual p25 photos 1 to 4 and p26 photo 4. Not measured.
TEX=os.path.join(K,'tex')       # tape pictures are made by tapes.py
def _tile(kind): return os.path.join(TEX,kind+'.png')
def _tmat(kind):
    m=bpy.data.materials.new('t'+kind); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(_tile(kind)); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.7; return m
for o in [q for q in bpy.data.objects if q.name.split('.')[0]=='rod' and q.location.x<0]: bpy.data.objects.remove(o,do_unlink=True)
for o in list(bpy.data.objects):                    # take away the simple left front lanes, peelers and the solid cavity
    if o.type!='MESH': continue
    n=o.name.split('.')[0]; v=[o.matrix_basis@q.co for q in o.data.vertices]; mx=max(q.x for q in v)
    if n=='cavity' or (n in ('pl','plr') and mx<0) or (n in ('bank','cov','rib') and mx<0 and max(q.y for q in v)<=191): bpy.data.objects.remove(o,do_unlink=True)
box('cvfloor',X0+4,X1-14,Y0+2,Y1-8,ZB+24,ZB+30,CAV,bevel=0); box('cvwall',-24,-18,Y0+2,Y1-8,ZB+30,-6,CAV,bevel=0); box('cvback',X0+10,-20,Y1-14,Y1-8,ZB+30,-6,CAV,bevel=0)
NL=13; LYR=lambda i: 62+(i-1)*10.0; XA,XB=-150,-60; ZL=20.0      # lane centre in y; lane floor
box('rbase',XA,XB,55,190,0,ZL,SLATE,bevel=1); NUMM=mat('numm',(.42,.44,.48),.6)
for i in range(1,NL+2): box('rrib',XA,XB,LYR(i)-5-.85,LYR(i)-5+.85,ZL,27.4,SLATE,bevel=.25)
box('rroof',-126,-92,56,188,23.4,27.8,SLATE,bevel=.4); box('rend',-67,XB,56,188,ZL,27.6,SLATE,bevel=.5)
for i in range(1,NL+1): text('ln',f'{i:02d}',5.4,NUMM,root,(-63.4,LYR(i),27.6),(0,0,90),.12)
# peelers: hinged outer lid, two rods, inner block, two ribbed rollers
WHT_=mat('peelw',(.86,.87,.86),.42,coat=.15); LID={}
for z,x in ((60,-266),(60,-272.5)): c_=cyl('prod',2.2,0,Y1-Y0-70,CHROME,root,(x,Y0+30,z),24); c_.rotation_euler=(math.radians(-90),0,0)
def yseg(n,pts,y0,y1,m,par): return slab(n,pts,y0,y1,m,par)
for i in range(1,NL+1):
    y=LYR(i); a,b=y-4.75,y+4.75; H=E(f'lid{i}',root,(-269,y,60)); LID[i]=H
    slab('lo',[(-34,-4),(-31,3),(-22,7),(-6,6),(-3,3),(-5,0),(-22,2),(-30,-6)],-4.75,4.75,WHT_,H); slab('li',[(5,3),(9,7),(24,7),(29,3),(29,-6),(24,-8),(9,-8),(5,-3)],-4.75,4.75,WHT_,E(f'in{i}',root,(-269,y,60)))
    for rx,rz,r_ in ((-236,52,5.2),(-229,45,4.6)):
        e=E(f'rr{i}',root,(rx,y,rz)); o=cyl('rrc',r_-.5,-3.6,3.6,WHT_,e,seg=32); o.rotation_euler=(math.radians(90),0,0)
        for k in range(16): t=k*math.pi/8; q=box('rrt',-.45,.45,-3.6,3.6,r_-.8,r_+.1,WHT_,e,0); q.rotation_euler=(0,t,0)
        cyl('rrf',r_+1.2,-4.4,-3.8,WHT_,e,seg=32).rotation_euler=(math.radians(90),0,0)
def lid_up(i,t,deg): LID[i].rotation_euler[1]=math.radians(deg); LID[i].keyframe_insert('rotation_euler',index=1,frame=F(t))
# reel bar and reels
BAR=E('bar',root,(-125,0,-178)); c_=cyl('rbar',3,0,430,CHROME,BAR,(0,-55,0),32); c_.rotation_euler=(math.radians(-90),0,0); RW=mat('reelw',(.80,.84,.86),.35,coat=.2)
for y in (-62,372): box('bbr',-133,-117,y,y+8,-190,-120,BODYW,bevel=1)
def reel(i,kind):
    e=E('reel'+kind,root,(-125,60+(i-1)*13.5,-178)); s=E('rspin'+kind,e)
    for y in (-5.2,4.6):
        o=lathe('rfl',[(6.8,0),(89,0),(89,.7),(6.8,.7)],RW,s,(0,y,0),96); o.rotation_euler=(math.radians(-90),0,0)
    o=lathe('rhub',[(6.8,0),(27,0),(27,9),(6.8,9)],RW,s,(0,-4.5,0),64); o.rotation_euler=(math.radians(-90),0,0); o=lathe('rtp',[(27,0),(80,0),(80,8),(27,8)],PAPER if kind!='dio' else SLATE,s,(0,-4,0),96); o.rotation_euler=(math.radians(-90),0,0)
    box('rlab',31,83,-6.35,-6.05,-15,15,LABEL,s,0); text('rlt',dict(res='10K',cap='0.1 uF',dio='DIODE')[kind],16 if kind=='res' else 12,CAV,s,(57,-6.75,0),(90,0,0),.15); return e,s
# ribbons that move along a path. pts = [(x,z,twist deg)]; y runs from yr at the reel to yl in the lane
class Ribbon:
    def __init__(s,n,pts,yr,yl,w,mt,step=2.0,uv=True,dy=0):
        P=[Vector((a,b)) for a,b,*_ in pts]; s.P=P; s.tw=[c[2] if len(c)>2 else 0 for c in pts]; s.S=[0]
        for a,b in zip(P,P[1:]): s.S.append(s.S[-1]+(b-a).length)
        s.L=s.S[-1]; s.yr,s.yl,s.w,s.step,s.n=yr,yl,w,step,int(s.L/step)+2; s.dy=dy; me=bpy.data.meshes.new(n); me.from_pydata([(0,0,0)]*(2*s.n),[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(s.n-1)]); u=me.uv_layers.new(); s.head=lambda t:0
        for f in me.polygons:
            for l in f.loop_indices:
                k,sd=divmod(me.loops[l].vertex_index,2); u.data[l].uv=(-(k*step)/4.0,sd)
        me.materials.append(mt); s.me=me; s.o=bpy.data.objects.new(n,me); sc.collection.objects.link(s.o); s.o.parent=root
    def at(s,q):
        q=max(0,min(s.L,q)); i=max(k for k in range(len(s.S)-1) if s.S[k]<=q); f=(q-s.S[i])/max(1e-6,s.S[i+1]-s.S[i]); p=s.P[i].lerp(s.P[i+1],f); d=(s.P[i+1]-s.P[i]).normalized(); g=min(1,q/(s.L*.45)); g=g*g*(3-2*g); return p,d,s.tw[i]+(s.tw[i+1]-s.tw[i])*f,s.yr+(s.yl-s.yr)*g
    def set(s,t):
        h=s.head(t); co=[]
        for k in range(s.n):
            p,d,a,y=s.at(h-k*s.step); a=math.radians(a); nx,nz=-d.y,d.x; c,q=math.cos(a)*s.w/2,math.sin(a)*s.w/2; co+=[p.x-nx*q,y-c+s.dy,p.y-nz*q,p.x+nx*q,y+c+s.dy,p.y+nz*q]
        s.me.vertices.foreach_set('co',co); s.me.update()
RIB=[]
def smooth(pts,n=10):                               # Catmull-Rom through the points so the tape bends, not folds
    o=[]; Q=[pts[0]]+list(pts)+[pts[-1]]
    for a,b,c,d in zip(Q,Q[1:],Q[2:],Q[3:]):
        for i in range(n):
            t=i/n; o.append(tuple(.5*((2*b[k])+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c[k]+d[k])*t**3) for k in range(len(b))))
    return o+[tuple(pts[-1])]
TP=[(-205,-178,0),(-207,-150,0),(-214,-90,0),(-226,-30,0),(-231,0,0),(-226,15,0),(-212,20.6,0),(-195,20.8,0),(-170,20.8,0),(-150,20.8,0),(-120,20.8,0),(-90,20.8,0),(-68,20.8,0)]
FP_=[(-85.5,21.4,0),(-81.5,22.8,0),(-80.2,25.6,0),(-82.5,29.4,0),(-92,30.2,0),(-110,29.4,0),(-128,29.2,0),(-150,30,0),(-175,31,0),(-200,33.5,0),(-218,38,0),(-229,40.3,0),(-236,45.5,0),(-243,53,0),(-262,66,0)]
FLM=glass('film',(.86,.93,.97),.22); TM={k:_tmat(k) for k in ('res','cap','dio')}
def tape_in(i,kind,yr=None,pts=None): r_=Ribbon('tp'+kind,smooth(pts or TP),60+(i-1)*13.5 if yr is None else yr,LYR(i),8,TM[kind]); RIB.append(r_); return r_
def film_in(i): r_=Ribbon(f'fl{i}',smooth(FP_),LYR(i),LYR(i),5.4,FLM,dy=-1.2); RIB.append(r_); return r_
def ramp(*ks):                                      # ramp((t,v),(t,v)..) eased between keys
    def f(t):
        if t<=ks[0][0]: return ks[0][1]
        for (a,u),(b,v) in zip(ks,ks[1:]):
            if t<=b: x=(t-a)/(b-a); return u+(v-u)*x*x*(3-2*x)
        return ks[-1][1]
    return f
def _upd(scene,*a):
    for r_ in RIB: r_.set(scene.frame_current/FPS)
bpy.app.handlers.frame_change_post.append(_upd)
sat=lambda r_,x: min((abs(r_.at(q)[0].x-x)+(0 if r_.at(q)[0].y>10 else 999),q) for q in [k*.5 for k in range(int(r_.L*2))])[1]      # path length where the lane part of the tape reaches x
