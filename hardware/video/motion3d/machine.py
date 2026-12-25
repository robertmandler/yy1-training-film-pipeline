# Whole YY1: body, frame, two-panel cover, screens, side rails, peelers. exec() after kit.py.
# Shape read off the manual p6 picture and NeoDen's unboxing video (cover shut at 2:48 and 2:56). NOT measured.
X0,X1,Y0,Y1=-222,422,-80,470; ZB=-365; ZV=330; ZR=520; YR=95
def drop(*names):
    for o in list(bpy.data.objects):
        if o.name.split('.')[0] in names: bpy.data.objects.remove(o,do_unlink=True)
drop('deck','wall','beltL','railL','rail','rh')
CREAM=mat('cream',(.80,.77,.68),.42,coat=.25); BODYW=mat('bodyw',(.86,.85,.80),.4,coat=.2); PLAST=mat('plast',(.88,.89,.90),.38); CAV=mat('cav',(.012,.012,.013),.35)
STN=mat('station',(.80,.62,.34),.5,noise=5); GREY=mat('grey',(.36,.35,.37),.6,noise=5); TABLE=mat('table',(.10,.105,.115),.65,noise=2); ROOM=mat('room',(.50,.47,.43),.8); ORANGE=mat('orbelt',(.42,.10,.04),.6)
def glass(n,col=(.50,.51,.56),gl=.08):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); a=nt.nodes.new('ShaderNodeBsdfTransparent'); a.inputs[0].default_value=(*col,1)
    g=nt.nodes.new('ShaderNodeBsdfPrincipled'); g.inputs['Base Color'].default_value=(.02,.02,.025,1); g.inputs['Roughness'].default_value=.08; x=nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=gl
    nt.links.new(a.outputs[0],x.inputs[1]); nt.links.new(g.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'; m.use_transparent_shadow=True; return m
SMOKE=glass('smoke')
def picture(path,strength=1.0):
    m=bpy.data.materials.new('pic'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path)
    b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Roughness'].default_value=.25; nt.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=strength; return m
def plane(n,w,h,m,parent,loc=(0,0,0)):          # upright, facing -y
    me=bpy.data.meshes.new(n); me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]); u=me.uv_layers.new()
    for l,c in zip(u.data,((0,0),(1,0),(1,1),(0,1))): l.uv=c
    return obj(n,me,m,parent,loc=loc)
# deck, body
box('deck',X0,X1,Y0,Y1,-6,0,CREAM,bevel=1.5); box('front',X0,X1,Y0-6,Y0,ZB+22,0,BODYW,bevel=1); box('cavity',X0+14,X1-14,Y0+2,Y1-8,ZB+30,-8,CAV,bevel=0)
for x in (X0,X1-46): box('foot',x,x+46,Y0-4,Y0+30,ZB,ZB+22,CAV,bevel=2); box('foot2',x,x+46,Y1-34,Y1,ZB,ZB+22,CAV,bevel=2)
box('stripe',X0+30,X1-30,Y0-6.6,Y0-5.9,ZB+62,ZB+66,CAV,bevel=0)
for x in (X0,X1-10): box('sideR',x,x+10,Y1-62,Y1,ZB+22,0,BODYW,bevel=1); box('sideF',x,x+10,Y0,Y0+26,ZB+22,0,BODYW,bevel=1)
# card slot, switch, power socket: right-hand rear post, top to bottom
PX_=X1; box('plate',PX_,PX_+2,Y1-52,Y1-14,-250,-70,SATIN,bevel=.6)
box('slot',PX_+1.6,PX_+2.5,Y1-29,Y1-25.6,-125,-93,CAV,bevel=0); box('slotr',PX_+1.6,PX_+2.8,Y1-30,Y1-29,-126,-92,STEEL,bevel=.2); SLOT=(PX_+2,Y1-27.3,-109)
def slabx(n,pts,x0,x1,m,parent=root): return extrude_x(n,pts,x0,x1,m) if parent is root else None
extrude_x('icon',[(Y1-42,-93),(Y1-35,-93),(Y1-35,-125),(Y1-39,-125),(Y1-42,-121)],PX_+2,PX_+2.4,PLAST)
box('swh',PX_+1.5,PX_+3.4,Y1-40,Y1-24,-178,-150,BLACK,bevel=.5); SW=E('switch',root,(PX_+3.4,Y1-32,-164)); box('rock',-2,3,-6.5,6.5,-12.5,12.5,mat('rocker',(.10,.105,.12),.3),SW,1)
def switch(t,on):
    SW.rotation_euler[1]=math.radians(-9 if on else 9)
    if t is not None: SW.keyframe_insert('rotation_euler',index=1,frame=F(t))
switch(None,False)
box('jackb',PX_+1.5,PX_+3.4,Y1-38,Y1-24,-222,-206,BLACK,bevel=.6); o=cyl('jin',4.2,0,2.4,STEEL,root,(PX_+1.5,Y1-31,-214)); o.rotation_euler=(0,math.radians(90),0)
# screens on the front
def panel(x0,x1,z0,z1,tilt):
    e=E('panel',root,((x0+x1)/2,Y0-12,(z0+z1)/2)); w,h=x1-x0,z1-z0; box('hous',-w/2,w/2,-7,16,-h/2,h/2,PLAST,e,6); e.rotation_euler=(math.radians(tilt),0,0); return e
TS=panel(92,338,-225,-28,-14); plane('tsb',222,172,CAV,TS,(0,-7.4,0)); TSCREEN=plane('ts',206,128,CAV,TS,(0,-7.8,0))
CD=panel(-190,-10,-128,-30,-14)
for x in (-44,44): plane('cd',74,68,CAV,CD,(x,-7.4,0))
def set_touch(path): TSCREEN.data.materials.clear(); TSCREEN.data.materials.append(picture(path,.9))
o=cyl('peelh',17,0,8,PLAST,root,(-130,Y0-6,-205)); o.rotation_euler=(math.radians(90),0,0)
# frame
def bar_yz(n,x0,x1,a,b,wd,m=BLACK):            # bar in the side plane from a to b (y,z)
    d=Vector((b[0]-a[0],b[1]-a[1])).normalized(); p=Vector((-d.y,d.x))*wd/2
    return extrude_x(n,[(a[0]+p.x,a[1]+p.y),(b[0]+p.x,b[1]+p.y),(b[0]-p.x,b[1]-p.y),(a[0]-p.x,a[1]-p.y)],x0,x1,m)
for x0,x1 in ((X0-2,X0+12),(X1-12,X1+2)):
    bar_yz('post',x0,x1,(Y0+6,-120),(Y0+6,ZV+3),16); bar_yz('slope',x0,x1,(Y0+6,ZV),(YR,ZR),16); bar_yz('roofb',x0,x1,(YR-3,ZR),(Y1-8,ZR),16); bar_yz('rpost',x0,x1,(Y1-8,ZR+8),(Y1-8,-120),16)
    xm=(x0+x1)/2; extrude_x('pane',[(Y0+10,6),(Y0+10,ZV),(YR,ZR-4),(Y1-12,ZR-4),(Y1-12,6)],xm-1.5,xm+1.5,SMOKE)
box('roof',X0+12,X1-12,YR+10,Y1-12,ZR+2,ZR+5,SMOKE,bevel=0); box('rear',X0+12,X1-12,Y1-10,Y1-7,140,ZR-6,SMOKE,bevel=0)
box('xb1',X0+12,X1-12,YR-4,YR+12,ZR-10,ZR+4,ALU,bevel=1); box('xb2',X0+12,X1-12,Y1-16,Y1-4,ZR-60,ZR-44,ALU,bevel=1); box('xb3',X0+12,X1-12,Y1-16,Y1-4,ZR-10,ZR+4,ALU,bevel=1)
# cover: upper panel swings on the roof edge, front panel hangs from it and stays plumb
AL=math.hypot(YR-Y0-0,ZR-ZV); CLOSED=math.degrees(math.atan2(ZR-ZV,YR-Y0)); OPEN=-94.0; LB=AL-12
LA=E('lidA',root,((X0+X1)/2,YR-2,ZR+11)); W2=(X1-X0)/2-4; box('lidAp',-W2,W2,-AL,0,-1.5,1.5,SMOKE,LA,0)
LBE=E('lidB',LA,(0,-AL,0)); box('lidBp',-W2,W2,-9,-6,-LB,4,SMOKE,LBE,0)
EDGE=mat('edge',(.03,.03,.034),.3)
for a,b,c,d in ((-W2,-W2+3,-LB,4),(W2-3,W2,-LB,4),(-W2,W2,-LB,-LB+3),(-W2,W2,1,4)): box('edB',a,b,-9.6,-5.4,c,d,EDGE,LBE,.4)
for a,b,c,d in ((-W2,-W2+3,-AL,0),(W2-3,W2,-AL,0),(-W2,W2,-AL,-AL+3)): box('edA',a,b,c,d,-2.1,2.1,EDGE,LA,.4)
for x in (-W2+62,W2-62):
    box('hin',x-19,x+19,-16,14,-3,4,ALU,LA,1.2); box('hin2',x-19,x+19,-11,-4.5,-14,5,ALU,LBE,1)
    for z in (-60,-LB+42): cyl('hp',4.5,0,24,STEEL,LBE,(x,-8,z),24).rotation_euler=(math.radians(90),0,0)
    box('hb',x-7,x+7,-38,-29,-LB+33,-51,STEEL,LBE,3.5)
def lid(t,o):                                    # 1 open, 0 shut
    a=math.radians(CLOSED+(OPEN-CLOSED)*o)
    if t is None: LA.rotation_euler[0]=a; LBE.rotation_euler[0]=-a; return
    for e,v in ((LA,a),(LBE,-a)): e.rotation_euler[0]=v; e.keyframe_insert('rotation_euler',index=0,frame=F(t))
lid(None,1)
# inside: side rails, belts, gantry rail (rides with the head in y)
for x0,x1,b in ((X0+22,X0+48,X0+54),(X1-48,X1-22,X1-60)):
    box('srail',x0,x1,Y0+14,Y1-16,40,62,SATIN,bevel=1); box('srt',x0+6,x1-6,Y0+14,Y1-16,62,69,STEEL,bevel=.5); box('belt',b,b+6,Y0+20,Y1-24,44,46,ORANGE,bevel=0); box('spost',x0,x1,Y0+14,Y0+34,0,40,ALU,bevel=1); box('spost',x0,x1,Y1-50,Y1-20,0,40,ALU,bevel=1)
yf=E('ybeam',root,(0,0,PT+H0)); con=yf.constraints.new('COPY_LOCATION'); con.target=gan; con.use_x=con.use_z=False; con.owner_space=con.target_space='LOCAL'
box('rail',X0+44,X1-44,18,25,38,54,CHROME,yf,.6)
for i in range(11):
    o=lathe('rh',[(0,0),(3,0),(3,.4),(2.1,.45),(2.1,-.1),(0,-.1)],BLACK,yf,(X0+70+i*51,18,46),32,False); o.rotation_euler=(math.radians(90),0,0)
for x in (X0+18,X1-52): box('blk',x,x+34,8,42,28,64,ALU,yf,1.5)
# head cover plate, and the hose to the back right
def slab(n,pts,y0,y1,m,parent):
    k=len(pts); v=[(x,y0,z) for x,z in pts]+[(x,y1,z) for x,z in pts]; f=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); return obj(n,me,m,parent,.5)
slab('hplate',[(-12,62),(35,62),(35,88),(27,100)]+[(11.3+15.7*math.cos(a*math.pi/12),142+15.7*math.sin(a*math.pi/12)) for a in range(13)]+[(-4.4,100),(-12,88)],-16,-13,BLACK,fix)
for s in (-1,1): slab('yl',[(11.3+s*7,64),(11.3+s*9,64),(11.3+s*9,84),(11.3+s*15,97),(11.3+s*13,98),(11.3+s*7,85)],-16.6,-15.9,PLAST,fix)
box('hbody',-10,33,-13,14,60,128,SATIN,fix,1.5); box('hside',36,58,-4,14,60,140,BLACK,fix,1.5)
hz=bpy.data.curves.new('hose','CURVE'); hz.dimensions='3D'; hz.bevel_depth=6; s_=hz.splines.new('BEZIER'); s_.bezier_points.add(3)
HOSE=mat('hose',(.75,.73,.72),.35,coat=.4)
for p_,c_ in zip(s_.bezier_points,((40,20,170),(120,60,235),(230,120,205),(250,190,60))): p_.co=c_; p_.handle_left_type=p_.handle_right_type='AUTO'
hz.materials.append(HOSE); ho=bpy.data.objects.new('hose',hz); sc.collection.objects.link(ho); ho.parent=gan
# banks: open the gap where the up-looking camera sits
for o in bpy.data.objects:
    if o.name.split('.')[0] in ('bank','cov','rib') and o.type=='MESH' and min(v.co.y for v in o.data.vertices)>=204: o.location.y+=35
box('mid',-150,-62,190,240,0,20,SLATE,bevel=1); box('mid',250,338,190,240,0,20,SLATE,bevel=1)
UPC=(-88,215); box('upb',UPC[0]-20,UPC[0]+20,UPC[1]-20,UPC[1]+20,16,25,GREY,bevel=1.5); box('uppcb',UPC[0]-17,UPC[0]+17,UPC[1]-17,UPC[1]+17,25,25.8,PLAST,bevel=.2); box('uph',UPC[0]-8,UPC[0]+8,UPC[1]-8,UPC[1]+8,25.7,25.95,CAV,bevel=0)
UPLED=mat('upled',(1,.93,.7),.4,emit=.4)
for i in range(4):
    for sx,sy in ((-13+i*8.6,-13),(-13+i*8.6,13),(-13,-13+i*8.6),(13,-13+i*8.6)): box('uled',UPC[0]+sx-1.7,UPC[0]+sx+1.7,UPC[1]+sy-1.7,UPC[1]+sy+1.7,25.8,26.5,UPLED,bevel=.2)
lathe('uplens',[(0,25.9),(2.4,25.9),(3.2,27),(5.2,27),(5.4,25.9)],BLACK,root,(UPC[0],UPC[1],0),48,False)
# stick feeder, front right; peelers on both sides
box('stf',252,372,-30,50,0,22,GREY,bevel=2); box('stf2',262,366,-10,48,22,30,GREY,bevel=2); cyl('knob',7,30,46,ALU,root,(250,20,-18))
for i in range(4): box('stl',268,330,-6+i*13,-2+i*13,30,37,GREY,bevel=.8)
for s,xo in ((-1,X0),(1,X1)):
    q=lambda a,b: (xo+a,xo+b) if s>0 else (xo-b,xo-a)
    for y in (Y0+30,Y1-60): slab('brk',[(xo+s*a,z) for a,z in ((3,-120),(3,75),(34,75),(46,60),(46,-20))],y,y+4,BODYW,root)
    for z in (46,62): c_=cyl('rod',4,0,Y1-Y0-90,STEEL,root,(xo+s*30,Y0+32,z),24); c_.rotation_euler=(math.radians(-90),0,0)
    for y0 in (Y0+60,Y0+262): 
        box('pl',*q(34,38),y0,y0+180,40,92,PLAST,bevel=1)
        for i in range(18): box('plr',*q(38,42),y0+4+i*9.8,y0+6+i*9.8,44,90,PLAST,bevel=0)
# nozzle station: three slots, 1 opens right, 2 opens left, 3 opens right
def slabz(n,pts,z0,z1,m,parent=root,bev=.4):
    k=len(pts); v=[(x,y,z0) for x,y in pts]+[(x,y,z1) for x,y in pts]; f=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); return obj(n,me,m,parent,bev)
def text(n,s_,size,m,parent,loc,rot,ext=.05):
    c=bpy.data.curves.new(n,'FONT'); c.body=s_; c.size=size; c.extrude=ext; c.align_x='CENTER'; c.align_y='CENTER'; c.materials.append(m); o=bpy.data.objects.new(n,c); sc.collection.objects.link(o); o.parent=parent; o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]; return o
ST=E('station',root,(-140,22,0)); SY=15.5; SLOTS=[(16,1),(42,-1),(66,1)]     # slot centre x in the block, open side
def u(x0,x1,xc,side,w):                            # block outline with one slot cut from its open side
    arc=[(xc+side*-w*math.cos(a*math.pi/8-math.pi/2)*1,SY+w*math.sin(a*math.pi/8-math.pi/2)) for a in range(9)]
    if side>0: return [(x1,SY-w)]+arc+[(x1,SY+w),(x1,30),(x0,30),(x0,1),(x1,1)]
    return [(x0,SY-w)]+arc+[(x0,SY+w),(x0,30),(x1,30),(x1,1),(x0,1)]
slabz('sbase',[(-6,4),(-2,0),(84,0),(88,4),(88,28),(84,31),(-2,31),(-6,28)],0,7,STN,ST,.8)
for x0,x1,xc,sd in ((2,26,16,1),(34,54,42,-1),(54,76,66,1)):
    slabz('sbl',u(x0,x1,xc,sd,6.2),6.5,24,STN,ST,.5); slabz('stop',u(x0,x1,xc,sd,2.9),27.2,30.5,STN,ST,.5)
box('sw1',2,8,1,30,23,28,STN,ST,0); box('sw2',50,58,1,30,23,28,STN,ST,0)
for x,t_ in ((13,'1'),(45,'2'),(66,'3')): text('sn',t_,9,mat('stn2',(.62,.45,.20),.6),ST,(x,.85,15),(90,0,0))
for x in (30,83,-2): screw(x,4.5,7,ST,2.3)
def slot_pos(i): return (ST.location[0]+SLOTS[i-1][0],ST.location[1]+SY)
# ORIGIN sticker on the plate
box('stk',12,46,24.75,25,5,18,LABEL,bevel=0); text('stt','< ORIGIN',5.2,CAV,root,(29,24.7,11.5),(90,0,0))
# room
box('table',-6000,6000,-4000,1500,ZB-12,ZB,TABLE,bevel=0); box('room',-6000,6000,1500,1520,ZB-12,5000,ROOM,bevel=0)
area('rkey',(-700,-900,1300),(100,150,50),6,900,(1,.95,.88)); area('rrim',(1100,700,1200),(100,150,100),5,700,(.8,.9,1)); area('rfill',(900,-1100,500),(100,100,0),6,420,(.92,.95,1)); area('rwall',(100,300,1500),(100,1500,500),7,2600,(1,.88,.76))
for n_ in ('rfill','rwall','rrim','fill','low','wallwash','rim'): bpy.data.objects[n_].data.use_shadow=False      # shadow memory: only the two key lights cast
sc.view_settings.exposure=.45
