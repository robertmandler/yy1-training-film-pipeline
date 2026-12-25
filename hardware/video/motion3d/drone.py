# Soldering tools and the small drone for chapters 12 and 13. exec() after shop.py.
# The drone is a plain four-arm shape drawn for teaching. It is NOT measured from Robert's frame.
def tube(n,pts,r,m,par=root,nurbs=True):
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=4; c.use_fill_caps=True; s=c.splines.new('NURBS' if nurbs else 'POLY'); s.points.add(len(pts)-1)
    for q,p in zip(s.points,pts): q.co=(*p,1)
    if nurbs: s.use_endpoint_u=True; s.order_u=min(4,len(pts))
    c.materials.append(m); o=bpy.data.objects.new(n,c); sc.collection.objects.link(o); o.parent=par; return o
COPPER=mat('copper',(.72,.33,.16),.35,metal=1); REDW=mat('redw',(.62,.02,.02),.4); BLKW=mat('blkw',(.02,.02,.022),.4); BODY=mat('body',(.10,.12,.15),.5); YELL=mat('yell',(.85,.55,.03),.45); JSTW=mat('jstw',(.82,.80,.72),.5); TISS=mat('tiss',(.93,.93,.95),.9); GRNA=mat('grna',(.05,.62,.22),.5,emit=.5); ORGA=mat('orga',(.95,.38,.03),.5,emit=.5); SHIN=mat('shin',(.80,.81,.83),.2,metal=1)
def dome(par,x,y,r,h,m=None,sy=1):
    pr=[(0,0)]+[(r*math.cos(a*math.pi/16),h*math.sin(a*math.pi/16)) for a in range(9)]; o=lathe('dome',pr,m or SHIN,par,(x,y,0),32,False); o.scale=(1,sy,1); return o
def iron(n='iron',lean=38,turn=-35):                                 # tip at 0,0,0; handle leans to the right and toward us
    e=E(n,root); t=E(n+'t',e); t.rotation_euler=(0,math.radians(lean),math.radians(turn)); lathe('it',[(0,0),(.35,.15),(1.5,9),(0,9)],TIN,t,closed=False); cyl('ib',2.3,9,46,CHROME,t); cyl('ic',4.2,46,52,BLACK,t); cyl('ih',6.2,52,140,mat(n+'h',(.05,.16,.42),.45),t); return e
def wire_solder(n='sw'): e=E(n,root); tube('sw',[(0,0,0),(-6,-3,5),(-20,-10,12),(-48,-26,16)],.4,TIN,e); return e
def braid(n='braid'):                                                # flat copper braid, working end at 0,0,0, runs off to the left
    e=E(n,root); 
    for k in range(5): 
        y=-.9+k*.45; tube('br',[(1.1,y,.10)]+[(-i*1.0,y+.18*(-1)**i,.10+max(0,i-5)*.16) for i in range(40)],.2,COPPER,e)
    return e
J1X=(7.88,9.86); J1Y=14.48
def j1(par,loc=(0,0,0)):                                             # on a board seen from the bottom; body toward the back edge, two legs down through the board
    e=E('j1',par,loc); box('jb',5.85,11.85,14.6,20.7,.05,4.6,JSTW,e,.25); box('jm',6.6,11.1,20.1,20.9,.8,4.0,BLACK,e,.1)
    for x in J1X: box('jl',x-.25,x+.25,J1Y-.25,J1Y+.25,-2.6,1.4,TIN,e,.03); box('jk',x-.25,x+.25,J1Y-.25,14.8,1.2,1.7,TIN,e,.03)
    return e
def bot(par,loc=(0,0,0),skip=(),dep=True):                           # finished board, bottom side up
    e=board('bb',par,loc); 
    if dep: deposits(e,'b',.1,SHIN)
    P_={}
    for n in [j[0] for j in JOB]:
        if n in skip: continue
        p=place(e,n,dz=.08); P_[n]=p
        for q in fillets(p,JP[n][1]): q.data.materials.clear(); q.data.materials.append(SHIN)
    return e,P_
def topdone(par,loc=(0,0,0),j=True):                                 # finished board, top side up, J1 underneath
    e=both(par,loc); deposits(e,'f',.1,SHIN); pt=place_top(e,.08); [q.data.materials.__setitem__(0,SHIN) for n,p in pt.items() if n!='U1' for q in fillets(p,'res')]
    if j: u=E('ju',e,(BW,0,-1.2)); u.rotation_euler=(0,math.pi,0); j1(u)
    return e
def legends(par,h=1.0): return [dome(par,BW-x,J1Y,.85,h) for x in J1X]
def xiao(par,loc=(0,0,0)):                                           # little computer board on pins: 21 x 17.8, USB socket at the back edge, underside at z=8.5
    e=E('xiao',par,loc); box('xb',0,17.8,0,21,8.5,9.7,mat('xpcb',(.02,.02,.025),.4),e,.1); box('xs',3,14.8,3,14,9.7,12.2,ALU,e,.2); box('xu',4.4,13.4,14.8,22.4,9.7,13.0,CHROME,e,1.0); box('xh',5.4,12.4,22.0,22.45,10.4,12.3,BLACK,e,.6)
    for x in (1.25,16.55):
        box('xp',x-1.25,x+1.25,.9,20.0,6.0,8.5,BLACK,e,.1)
        for i in range(7): cyl('xq',.32,-1.6,10.2,GOLD,e,(x,2.9+i*2.54,0),12)
    for x in (2.8,15): box('xk',x-.9,x+.9,16,18.6,9.7,10.8,CHROME,e,.1)
    return e
MX=32
def prop(par,cw,loc=(0,0,0),r=21,col=None):                          # three blades that push air DOWN when turned the given way
    e=E('prop',par,loc); m=col or YELL; cyl('ph',2.6,0,4.5,m,e)
    for k in range(3):
        a=E('pa',e); a.rotation_euler=(0,0,math.radians(120*k)); b=E('pb',a,(0,0,2.4)); b.rotation_euler=(math.radians(-24 if cw else 24),0,0)
        slabz('pl',[(1.5,-1.4),(r*.45,-3.6),(r*.9,-3.0),(r,-.6),(r*.92,2.0),(r*.4,2.7),(1.5,1.4)],-.35,.35,m,b,.15)
    return e
MOT=dict(FL=(-MX,MX,True),FR=(MX,MX,False),BL=(-MX,-MX,False),BR=(MX,-MX,True))   # True = clockwise seen from above
def drone(par=root,loc=(0,0,0),battery=True):                        # front is +y (away from us). Bench is z=0 under the four wire legs.
    e=E('drone',par,loc); H=26; r={}
    slabz('fr',[(-15,-20),(15,-20),(15,20),(-15,20)],H-2,H,BODY,e,1.0)
    for sx,sy in ((-1,1),(1,1),(-1,-1),(1,-1)):
        a=math.atan2(sy*(MX-14),sx*(MX-11)); L=math.hypot(MX-11,MX-14); t=E('arm',e,(sx*11,sy*14,0)); t.rotation_euler=(0,0,a); box('ar',0,L,-3,3,H-2.5,H+1,BODY,t,.8); x,y=sx*MX,sy*MX
        lathe('mp',[(3.7,H-9),(5.0,H-9),(5.0,H+5),(3.7,H+5)],BODY,e,(x,y,0),48); cyl('mc',3.6,H-11,H+7,CHROME,e,(x,y,0),48); tube('leg',[(x,y,H-9),(x+sx*3,y+sy*3,H-16),(x+sx*8,y+sy*8,.6)],.6,CHROME,e)
    for k,(x,y,cw) in MOT.items(): s_=E('sh'+k,e,(x,y,H+7)); cyl('sh',.4,0,5,CHROME,s_,seg=16); r[k]=s_
    b_=topdone(e,(BW/2,BH/2,H+6.5)); b_.rotation_euler=(0,0,math.pi);  # headlights HL1, HL2 are at the board's front edge, tail lights and J1 at its back edge
    [cyl('st',1.2,H,H+5,WHT2,e,(x,y,0),16) for x in (-6,6) for y in (-8,8)]; xiao(b_)
    bat=E('bat',e); 
    if battery:
        box('ba',-9,9,-17,15,H-11,H-2.2,mat('batt',(.10,.25,.55),.35),bat,1.5); box('bl',-7,7,-14,12,H-11.05,H-10.9,LABEL,bat,0)
    return e,r,bat
def arrow_arc(par,loc,cw,r=11,m=None):                               # three quarter circle with a head
    e=E('arc',par,loc); g=-1 if cw else 1; pts=[(r*math.cos(g*a*math.pi/24),r*math.sin(g*a*math.pi/24),0) for a in range(0,35)]; tube('at',pts,.9,m,e,False); x,y,_=pts[-1]; a=g*34*math.pi/24
    h=lathe('ah',[(0,0),(2.7,0),(0,6)],m,e,(x,y,0),32,False); d=Vector((-math.sin(a)*g,math.cos(a)*g,0)); h.rotation_mode='QUATERNION'; h.rotation_quaternion=d.to_track_quat('Z','Y'); return e
def arrow_down(par,loc,L=14,m=None): e=E('adn',par,loc); cyl('ad',.8,-L,0,m,e,seg=24); h=lathe('ah',[(0,-L-5),(2.4,-L),(0,-L)],m,e,(0,0,0),32,False); return e
def turn(o,t0,t1,revs,a0=0):                                         # + is anticlockwise from above
    LIN.add(o.name); mv(o,0,None,(0,0,a0)); mv(o,t0,None,(0,0,a0)); mv(o,t1,None,(0,0,a0+360*revs))
def palm(n='palm'):                                                  # open hand, facing -y, wrist down
    e=E(n,root); m=mat('glov',(.90,.91,.93),.7); box('pm',-20,20,-7,7,0,46,m,e,6)
    for i,(x,l) in enumerate(((-15,38),(-5,46),(5,43),(15,33))): t=E('pf',e,(x,0,40)); t.rotation_euler=(0,math.radians((i-1.5)*5),0); box('pg',-4.4,4.4,-4.4,4.4,0,l,m,t,4)
    t=E('pt',e,(-17,0,12)); t.rotation_euler=(0,math.radians(-48),0); box('ph',-5,5,-5,5,0,38,m,t,4.5); return e

def lead(b2):                                                        # battery on the bench behind the drone; with b2 at (0,-46,7) its plug sits in J1
    for x,m in ((-2,REDW),(2,BLKW)): tube('lw',[(x,-2,2),(x,6,3),(x*.8,12,10),(x*.8,17,20),(x*.8,28,22.5)],1,m,b2)
    box('lpp',-4,4,27,35.2,19.8,25.2,JSTW,b2,.4)
def spool(x,y,wire,a,b,col):                                         # reel of solder wire standing on its flange, name on top
    e=E('spool',root,(x,y,0)); cyl('s1',19,0,2.2,col,e); lathe('sw',[(9,2.2),(16.5,2.2)]+[(16.5+.45*math.sin(k*math.pi/2),2.2+k*.42) for k in range(1,48)]+[(9,22)],wire,e,closed=False); cyl('s2',19,22,24.2,col,e); cyl('sl',15.5,24.2,24.4,LABEL,e)
    text('sa',a,6.6,CAV,e,(0,3.2,24.5),(0,0,0),.05); text('sb',b,5.2,CAV,e,(0,-5.2,24.5),(0,0,0),.05); return e
def cross3(par,loc,r,m=None):                                        # red cross that faces up toward the camera
    e=E('x3',par,loc); e.rotation_euler=(math.radians(35),0,0); [tube('xx',[(-r*s,-r,0),(r*s,r,0)],1.5,m or REDC,e,False) for s in (1,-1)]; return e
