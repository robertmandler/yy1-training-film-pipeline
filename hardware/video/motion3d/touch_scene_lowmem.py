# 3D sample: "Lower it until it just touches". Modelled from photos of SN 249 and the manual.
# Proportions are read off photographs, NOT measured. All sizes in mm; root is scaled 0.01.
# blender -b --factory-startup -P touch_scene.py -- still 90 400 ...   |   -- anim START END
import bpy, bmesh, math, sys, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE=os.path.dirname(os.path.abspath(__file__)); S=0.01; FPS=30
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def F(t): return int(round(t*FPS))
END=F(51.0)
root=bpy.data.objects.new('root',None); sc.collection.objects.link(root); root.scale=(S,S,S)

def mat(n,col,rough=.4,metal=0,emit=0,trans=0,coat=0,noise=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat
    if emit: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=emit
    if trans: b.inputs['Transmission Weight'].default_value=trans
    if noise:
        t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=noise; t.inputs['Detail'].default_value=6
        c=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(c.outputs['Object'],t.inputs['Vector'])
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.05
        nt.links.new(t.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
    return m
BLUE=mat('tray',(.16,.47,.78),.42,coat=.15,noise=3); BLACK=mat('blk',(.012,.012,.014),.32); SATIN=mat('satin',(.02,.021,.024),.5,noise=6)
CHROME=mat('chrome',(.78,.77,.74),.16,1); BRASS=mat('brass',(.62,.53,.34),.24,1); STEEL=mat('steel',(.33,.34,.35),.38,1)
ALU=mat('alu',(.72,.72,.72),.36,1,noise=8); DECK=mat('deck',(.74,.70,.60),.35,coat=.2); SLATE=mat('slate',(.06,.07,.085),.55,noise=4)
PAPER=mat('paper',(.86,.84,.79),.75,noise=9); UNDER=mat('under',(.55,.53,.48),.6); WHITE=mat('white',(.8,.82,.84),.35)
LEDB=mat('ledb',(.86,.85,.8),.4); GOLD=mat('gold',(.85,.62,.25),.25,1); LENS=mat('lens',(.95,.16,.07),.12,coat=1); WALL=mat('wall',(.42,.36,.30),.7)
GLOW=mat('glow',(1,.97,.9),.5,emit=6); LABEL=mat('lab',(.75,.75,.75),.5); BELT=mat('belt',(.5,.13,.06),.6)

def obj(name,me,m,parent=root,bevel=0,smooth=False,loc=(0,0,0)):
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); o.parent=parent; o.location=loc
    if m: o.data.materials.append(m)
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3; b.limit_method='ANGLE'; b.harden_normals=True
    if smooth or bevel:
        for p in me.polygons: p.use_smooth=True
    return o
def box(n,x0,x1,y0,y1,z0,z1,m,parent=root,bevel=.3):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector(((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0)))
    me=bpy.data.meshes.new(n); bm.to_mesh(me); return obj(n,me,m,parent,bevel)
def lathe(n,prof,m,parent=root,loc=(0,0,0),seg=96,closed=True):
    v=[];f=[];k=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        v+=[(r*math.cos(a),r*math.sin(a),z) for r,z in prof]
    for i in range(seg):
        j=(i+1)%seg
        for q in range(k if closed else k-1):
            w=(q+1)%k; f.append((i*k+q,j*k+q,j*k+w,i*k+w))
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); bm=bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me)
    o=obj(n,me,m,parent,loc=loc,smooth=True); e=o.modifiers.new('b','BEVEL'); e.width=.12; e.segments=2; e.angle_limit=.6; e.harden_normals=True
    return o
def cyl(n,r,z0,z1,m,parent=root,loc=(0,0,0),seg=64): return lathe(n,[(0,z0),(r,z0),(r,z1),(0,z1)],m,parent,loc,seg,False)
def extrude_x(n,poly,x0,x1,m):
    k=len(poly); v=[(x0,y,z) for y,z in poly]+[(x1,y,z) for y,z in poly]
    f=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me)
    return obj(n,me,m,bevel=.35)
def screw(x,y,z,parent=root,r=1.6,rot=None):
    o=lathe('scr',[(0,0),(r,0),(r,.9),(r*.55,1),(r*.55,.4),(0,.4)],CHROME,parent,(x,y,z),32,False)
    if rot: o.rotation_euler=rot
    return o

# ---------- tray, strip ----------
ZT=23.6                                  # tape top
LY=[-14,0,14]; TW=8.0
def profile(lips):
    top=ZT+(1.5 if lips else .1); p=[(-23,0),(23,0),(23,top)]
    for c in reversed(LY):
        b,f=c+TW/2+.12,c-TW/2-.12
        if lips: p+=[(b-.55,top),(b-.55,ZT+.25),(b,ZT+.25)]
        else: p+=[(b,top)]
        p+=[(b,ZT-.97),(b-1.2,ZT-.97),(b-1.2,ZT-7),(f+3,ZT-7),(f+3,ZT-.97),(f,ZT-.97)]
        if lips: p+=[(f,ZT+.25),(f+.55,ZT+.25),(f+.55,top)]
        else: p+=[(f,top)]
    return p+[(-23,top)]
extrude_x('trayA',profile(False),0,24,BLUE); extrude_x('trayB',profile(True),24,205,BLUE)
for c in LY: lathe('pin',[(0,ZT-3),(.68,ZT-3),(.68,ZT+.75),(.4,ZT+1.0),(0,ZT+1.05)],CHROME,loc=(3,c-TW/2+1.75,0),closed=False,seg=32)
strip=bpy.data.objects.new('strip',None); sc.collection.objects.link(strip); strip.parent=root; strip.location=(150,14,ZT)
cu=bpy.data.curves.new('tape','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=.475; cu.resolution_u=8
def poly(pts):
    s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for q,(x,y) in zip(s.points,pts): q.co=(x-150,y,0,1)
    s.use_cyclic_u=True
poly([(.8,-4),(150,-4),(150,4),(.8,4)]); N=36
PX=[5+4*k for k in range(N)]; PY=1.25                       # pocket centre, tape coords (hole side = operator side)
for k in range(N):
    poly([(3+4*k+.75*math.cos(a*math.pi/12),-2.25+.75*math.sin(a*math.pi/12)) for a in range(24)])
    x=PX[k]; poly([(x-.78,PY-1.18),(x+.78,PY-1.18),(x+.78,PY+1.18),(x-.78,PY+1.18)])
tp=bpy.data.objects.new('tape',cu); sc.collection.objects.link(tp); tp.parent=strip; tp.location=(0,0,-.475); cu.materials.append(PAPER)
box('und',.8-150,0,PY-1.6,PY+1.6,-1.0,-.95,UNDER,strip,0)
leds=[]
for k in range(N):
    e=bpy.data.objects.new(f'led{k}',None); sc.collection.objects.link(e); e.parent=strip; e.location=(PX[k]-150,PY,-.76)
    box('sub',-.62,.62,-1,1,0,.32,LEDB,e,.03); box('ga',-.63,.63,-1.02,-.68,-.01,.36,GOLD,e,.03); box('gb',-.63,.63,.68,1.02,-.01,.36,GOLD,e,.03)
    box('len',-.6,.6,-.64,.64,.32,.80,LENS,e,.09); leds.append(e)
PT=ZT+.04                                # top of the part, world mm

# ---------- deck and surroundings ----------
box('deck',-420,620,-260,440,-6,0,DECK,bevel=0)
box('origin',-9,214,25,26.6,0,ZT+3.2,ALU,bevel=.3); box('originL',-9,214,25,33,ZT+1.6,ZT+3.2,ALU,bevel=.3)
for x in (-3,206): screw(x,29,ZT+3.2,r=2.2)
for X0 in (-150,250):
    for Y0,Y1 in ((55,190),(205,330)):
        box('bank',X0,X0+88,Y0,Y1,0,24,SLATE,bevel=2); box('cov',X0+26,X0+60,Y0+1,Y1-1,24,28,SLATE,bevel=.6)
        y=Y0+3
        while y<Y1-6: box('rib',X0+3,X0+85,y,y+2.2,24,27.4,SLATE,bevel=.3); y+=9.6
box('wall',-600,800,430,436,-10,400,WALL,bevel=0); box('beltL',-175,-165,-200,430,38,40,BELT,bevel=0); box('railL',-200,-180,-200,430,20,40,ALU)

# ---------- head ----------
def E(n,p,l=(0,0,0)):
    o=bpy.data.objects.new(n,None); sc.collection.objects.link(o); o.parent=p; o.location=l; return o
H0=20.0; NY=14+PY
gan=E('gantry',root,(PX[0],NY,PT))
fix=E('fixed',gan,(0,0,H0))
def make_head(parent):
    noz=E('noz',parent,(0,0,11.2)); inn=E('inn',noz,(0,0,-11.2)); tip=E('tip',inn); head=parent; parent=inn
    lathe('cone',[(.5,0),(.9,0),(.95,.5),(1.75,5.2),(.5,5.2)],BLACK,tip)
    lathe('disk',[(.5,5),(5.4,5),(5.5,5.25),(5.4,5.7),(2.3,5.8),(2.1,6.5),(.5,6.5)],BLACK,tip)
    cyl('shank',1.55,5.8,15.2,BLACK,parent)
    c=bpy.data.curves.new('sp','CURVE'); c.dimensions='3D'; c.bevel_depth=.21; c.bevel_resolution=4; s=c.splines.new('POLY'); n=260; s.points.add(n-1)
    for i in range(n):
        a=i/(n-1); s.points[i].co=(2.25*math.cos(a*5*2*math.pi),2.25*math.sin(a*5*2*math.pi),a*3.3,1)
    c.materials.append(STEEL); sp=bpy.data.objects.new('spring',c); sc.collection.objects.link(sp); sp.parent=parent; sp.location=(0,0,5.9)
    lathe('coll',[(0,9.3),(2.75,9.3),(2.75,11.2),(0,11.2)],BLACK,parent,closed=False)
    parent=head
    lathe('ring',[(0,11.2),(4.1,11.2),(4.4,11.6),(4.4,13.4),(4.1,13.7),(4.1,14.6),(4.4,14.9),(4.4,15.6),(0,15.6)],BRASS,parent,closed=False)
    lathe('barr',[(0,15.6),(4.15,15.6),(4.15,20.4),(3.3,20.8),(3.3,22.4),(0,22.4)],CHROME,parent,closed=False)
    for a in (200,340):
        b=bpy.data.meshes.new('ball'); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=.95); bm.to_mesh(b)
        obj('ball',b,CHROME,parent,smooth=True,loc=(4.35*math.cos(math.radians(a)),4.35*math.sin(math.radians(a)),12.5))
    box('mplate',-11,11,-11,11,22.4,25,BLACK,parent,.5); box('mcap',-10.6,10.6,-10.6,10.6,25,31,BLACK,parent,1.2)
    z=31
    while z<51: box('lam',-10.4,10.4,-10.4,10.4,z,z+.82,SATIN,parent,.12); z+=.95
    box('mtop',-10.6,10.6,-10.6,10.6,51,58,BLACK,parent,1.2); box('conn',-5.2,5.2,-11.6,-6,53,63,WHITE,parent,.5)
    for i in range(5): box('pin',-4+i*2-.3,-4+i*2+.3,-11.9,-11.5,54,55.6,STEEL,parent,0)
    for x in (-8.7,8.7): screw(x,-11,23.7,parent,1.4,(math.radians(90),0,0))
    return tip,sp,noz
h1=E('head1',gan,(0,0,H0)); tip1,sp1,noz1=make_head(h1)
h2=E('head2',fix,(22.6,0,0)); make_head(h2)
box('back',-13,36,12.2,15,8,75,SATIN,fix,.6); box('lr1',-3,3,10.9,12.4,14,70,STEEL,fix,.2); box('lr2',19.6,25.6,10.9,12.4,14,70,STEEL,fix,.2)
box('needle',-21,-14.5,-4,-2.4,6,58,STEEL,fix,.5); box('ndl2',-21.6,-20.9,-4,3,6,34,STEEL,fix,.2); box('ntip',-18.2,-17.3,-3.6,-2.8,2.6,6.5,STEEL,fix,.15)
for z in (16,38): screw(-17.7,-4,z,fix,1.8,(math.radians(90),0,0))
box('camb',35,52,-7,9,20,27,WHITE,fix,1); 
for x in (38.5,48.5): cyl('post',1.5,27,56,BRASS,fix,(x,-4,0),32)
box('pcb',34,55,-8,10,56,57.6,mat('pcb',(.35,.36,.22),.5),fix,.2); cyl('lens',5,14,52,BLACK,fix,(43.5,2,0)); cyl('glow',6.5,19.4,20,GLOW,fix,(43.5,1,0))
rail=box('rail',-520,560,18,25,38,54,CHROME,fix,.6)
for i in range(-9,10): 
    o=lathe('rh',[(0,0),(3,0),(3,.4),(2.1,.45),(2.1,-.1),(0,-.1)],BLACK,fix,(i*55+20,18,46),32,False); o.rotation_euler=(math.radians(90),0,0)

# ---------- animation ----------
def key(o,path,t,val,idx=-1,interp='BEZIER'):
    if idx>=0: getattr(o,path)[idx]=val
    else: setattr(o,path,val)
    o.keyframe_insert(path,index=idx,frame=F(t))
Hk=[]                                     # (time, height of holder above the part)
def H(t,h): Hk.append((t,h))
def step(t,h,d=.16): H(t,Hk[-1][1]); H(t+d,h)
H(0,8)
for i,h in enumerate((6.2,4.8,3.5,2.4,1.5,.8,.3,0)): step(.55+i*.5,h)
H(5.85,0); H(5.9,1.6); H(8.2,1.6); H(9.0,0); H(10.15,0); H(10.7,-.75); H(12.3,-.75); H(12.9,0); H(15.0,0)
H(15.05,2.2); H(15.6,2.2)
for i,h in enumerate((1.5,.95,.45)): step(15.9+i*.6,h)
H(21.3,.45); H(21.35,7); H(21.7,7)
for i in range(3):                        # reaches for each part, always short
    a=21.7+i*1.85; H(a+.5,.45); H(a+.85,.45); H(a+1.3,7); H(a+1.85,7)
H(27.3,9); H(29.25,9); H(29.3,20); H(30.2,20); H(32.6,0); H(39.35,0)
H(39.4,9); H(40.2,9); H(41.2,1.97); H(42.7,1.97); H(43.1,6); H(46.3,6)
H(46.4,3); H(47.2,0); H(47.8,0); H(49.2,9.5); H(51,10.5)
seen=set()
for t,h in Hk:
    f=F(t)
    while f in seen: f+=1
    seen.add(f); h1.location[2]=h; h1.keyframe_insert('location',index=2,frame=f)
def press(t,p):                           # tip stays on the part while the spring closes
    tip1.location[2]=p; tip1.keyframe_insert('location',index=2,frame=F(t)); sp1.location[2]=5.9+p; sp1.keyframe_insert('location',index=2,frame=F(t))
    sp1.scale[2]=(3.3-p)/3.3; sp1.keyframe_insert('scale',index=2,frame=F(t))
for t,p in ((0,0),(10.15,0),(10.7,.75),(12.3,.75),(12.9,0),(51,0)): press(t,p)
gx=[(0,0),(22.95,0),(23.5,4),(24.8,4),(25.35,8),(26.65,8),(29.25,8),(29.3,0),(51,0)]
for t,x in gx: key(gan,'location',t,PX[0]+x,0)
# strip not seated: left end rides up on the pin, then drops home
A=math.radians(.78)
for t,a in ((0,0),(39.35,0),(39.4,A),(43.3,A),(43.6,0),(51,0)): key(strip,'rotation_euler',t,a,1)
# nozzle not seated: hangs low and crooked, then clicks up
for q,rr,d in ((0,0,0),(44.03,0,0),(44.07,8,-2.6),(45.0,8,-2.6),(45.25,0,0),(51,0,0)):
    noz1.rotation_euler[1]=math.radians(rr); noz1.keyframe_insert('rotation_euler',index=1,frame=F(q))
    noz1.location[2]=11.2+d; noz1.keyframe_insert('location',index=2,frame=F(q))
# the good pick at the end: the part goes up with the nozzle
L=leds[0]
def fcs(o):
    a=o.animation_data.action
    try: return list(a.fcurves)
    except AttributeError: return [fc for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
for f in range(F(47.7),END+1):
    sc.frame_set(f); L.location[2]=-.76+max(0,h1.location[2]); L.keyframe_insert('location',index=2,frame=f)
L.location[2]=-.76; L.keyframe_insert('location',index=2,frame=0); L.keyframe_insert('location',index=2,frame=F(47.7))
for o in (h1,gan,strip,tip1,sp1,noz1):
    for fc in fcs(o):
        for k in fc.keyframe_points: k.interpolation='BEZIER'; k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'

# ---------- cameras: (start, lens, fstop, focus, [(t, eye, look)...]) ----------
Z=PT; P=(PX[0],NY,Z)
shots=[
 (0,   46,1.1,(5,NY,Z+4),[(0,(-62,-118,Z+50),(17,10,Z+17)),(5.9,(-34,-78,Z+27),(9,12,Z+9))]),
 (5.9, 85,2.0,(5,NY-1,Z+1.5),[(5.9,(19,-37,Z+10),(5.0,NY,Z+4.3)),(15.0,(15,-34,Z+7.5),(5.0,NY,Z+3.9))]),
 (15.03,100,2.4,(5,NY-1,Z+.4),[(15.0,(13,-25,Z+3.6),(5.2,NY,Z+1.5)),(21.33,(11,-20,Z+2.3),(5.2,NY,Z+.95))]),
 (21.33,60,1.8,(9,NY,Z+2),[(21.3,(26,-46,Z+19),(8,NY,Z+4.6)),(27.2,(32,-44,Z+17),(11,NY,Z+4.6))]),
 (27.2,90,2.0,(13,NY-1,Z+9),[(27.2,(-2,-26,Z+7.0),(13,NY,Z+10.0)),(29.27,(2,-25,Z+6.0),(13,NY,Z+10.2))]),
 (29.27,58,2.6,(5,NY,Z+4),[(29.27,(-6,-128,Z+20),(13,NY,Z+12.5)),(39.37,(4,-116,Z+16),(12,NY,Z+12))]),
 (39.37,62,2.0,(5,NY,Z+3),[(39.37,(-20,-52,Z+10),(8,NY-2,Z+3.2)),(44.07,(-15,-49,Z+8.5),(7.5,NY-2,Z+3.2))]),
 (44.07,72,2.0,(5,NY,Z+9),[(44.07,(-17,-46,Z+12),(5.5,NY,Z+10.8)),(46.37,(-14,-45,Z+11),(5.5,NY,Z+10.8))]),
 (46.37,64,1.7,(5,NY-1,Z+4),[(46.37,(20,-38,Z+9),(5.5,NY,Z+4.0)),(48.0,(22,-42,Z+10),(6,NY,Z+6)),(51,(27,-52,Z+13),(7,NY,Z+8.5))])]
for i,(t0,lens,fs,foc,ks) in enumerate(shots):
    cd=bpy.data.cameras.new(f'c{i}'); cd.lens=lens; cd.clip_start=.002; cd.clip_end=100; co=bpy.data.objects.new(f'c{i}',cd); sc.collection.objects.link(co); co.rotation_mode='QUATERNION'
    fo=E(f'f{i}',root,foc); cd.dof.use_dof=True; cd.dof.focus_object=fo; cd.dof.aperture_fstop=fs*2.6
    q0=None
    for t,e,l in ks:
        co.location=Vector(e)*S; q=(Vector(l)-Vector(e)).to_track_quat('-Z','Y')
        if q0 and q0.dot(q)<0: q.negate()
        q0=q; co.rotation_quaternion=q; co.keyframe_insert('location',frame=F(t)); co.keyframe_insert('rotation_quaternion',frame=F(t))
    m=sc.timeline_markers.new(f'c{i}',frame=F(t0)); m.camera=co
    if i==0: sc.camera=co
# ---------- light ----------
def area(n,loc,look,size,power,col):
    l=bpy.data.lights.new(n,'AREA'); l.size=size; l.energy=power; l.color=col; o=bpy.data.objects.new(n,l); sc.collection.objects.link(o)
    o.location=Vector(loc)*S; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area('key',(-150,-190,260),(10,15,25),1.4,58,(1,.95,.87)); area('rim',(170,170,170),(10,15,35),1.0,46,(.75,.87,1)); area('fill',(150,-230,90),(10,15,30),1.8,18,(.9,.95,1)); area('wallwash',(60,250,330),(60,430,90),1.6,45,(1,.86,.72)); area('low',(-120,-60,40),(5,15,30),.5,4,(1,1,1))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.30,.34,.40,1); w.node_tree.nodes['Background'].inputs[1].default_value=.75
r=sc.render; r.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in type(r).bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
r.resolution_x=1920; r.resolution_y=1080; r.fps=FPS; sc.frame_start=0; sc.frame_end=END-1
sc.eevee.taa_render_samples=32; sc.eevee.use_raytracing=True; sc.eevee.use_shadow_jitter_viewport=False
sc.eevee.shadow_pool_size=os.environ.get('POOL','512'); r.use_motion_blur=False; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.25
r.image_settings.file_format='JPEG'; r.image_settings.quality=95
def camat(f):
    c=None
    for m in sorted(sc.timeline_markers,key=lambda m:m.frame):
        if m.frame<=f: c=m.camera
    return c
mode=args[0]
if mode=='still':
    for a in args[1:]:
        f=int(a); sc.frame_set(f); sc.camera=camat(f); r.filepath=os.path.join(os.environ['OUT'],f's_{f:04d}.jpg'); bpy.ops.render.render(write_still=True)
elif mode=='track':
    out={}
    for f in range(END):
        sc.frame_set(f); c=camat(f); d=bpy.context.evaluated_depsgraph_get()
        def px(p):
            v=world_to_camera_view(sc,c,Vector(p)*S); return [round(v.x*1920,1),round((1-v.y)*1080,1)]
        x=gan.location[0]; h=h1.location[2]; out[f]={'h':round(h,3),'tip':px((x+1.0,NY,Z+h)),'part':px((x+1.0,NY,Z)),'top':px((x-6.2,NY,Z+20)),'bot':px((x-6.2,NY,Z)),'cur':px((x-6.2,NY,Z+h))}
    json.dump(out,open(os.path.join(HERE,'track.json'),'w'))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'touch_scene.blend'))
else:
    os.makedirs(os.path.join(HERE,'frames'),exist_ok=True)
    for f in range(int(args[1]),int(args[2])):
        p=os.path.join(HERE,'frames',f'{f:04d}.jpg')
        if os.path.exists(p) and os.path.getsize(p)>20000: continue
        sc.frame_set(f); sc.camera=camat(f); r.filepath=p; bpy.ops.render.render(write_still=True)
