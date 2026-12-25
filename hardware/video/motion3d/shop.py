# Workbench set and hand tools for chapters 10 to 13. exec() after board.py. Stencil openings: tex/paste.json, read from the paste gerbers (52 bottom, 60 top).
PASTE=json.load(open(os.path.join(K,'tex','paste.json')))
WOOD=mat('wood',(.30,.31,.33),.75,noise=2); FOIL=mat('foil',(.30,.31,.33),.55,metal=.55); BLADE=mat('blade',(.75,.76,.78),.2,metal=1); HANDL=mat('handl',(.55,.07,.05),.45); CLOTH=mat('cloth',(.85,.86,.88),.95,noise=6); TAPEM=mat('kapt',(.75,.45,.06),.35)
def bench(keep=()):                                                  # hide the machine, keep the plate, put a table under it
    ok=set([PLATE]+list(PLATE.children_recursive)+list(keep))
    for o in list(bpy.data.objects):
        if o.type in ('MESH','CURVE','FONT') and o not in ok: o.hide_render=True
    box('bench',-900,900,-900,900,-12,0,WOOD,bevel=0); box('bwall',-3000,3000,900,910,-12,1800,ROOM,bevel=0); PLATE.location=(-cx,-cy,0)
def paste_mat():
    m=bpy.data.materials.new('pastem'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.27,.28,.30,1); b.inputs['Roughness'].default_value=.85; b.inputs['Metallic'].default_value=.25; return m
SOL=paste_mat()
def melt(t0,t1,m=None):                                              # grey and grainy to bright and shiny
    b=(m or SOL).node_tree.nodes['Principled BSDF']
    for k,a,z in (('Base Color',(.27,.28,.30,1),(.80,.81,.83,1)),('Roughness',.85,.16),('Metallic',.25,1.0)):
        for t,v in ((0,a),(t0,a),(t1,z)): b.inputs[k].default_value=v; b.inputs[k].keyframe_insert('default_value',frame=F(t))
def mid(p): return sum(q[0] for q in p)/len(p),sum(q[1] for q in p)/len(p)
def deposits(parent,side='b',h=.12,m=None,grow=1.0):
    out=[]
    for p in PASTE[side]:
        x,y=mid(p); pts=[(x+(a-x)*grow*.97,y+(b-y)*grow*.97) for a,b in p]; out.append((x,y,slabz('dep',pts,.0,h,m or SOL,parent,.03)))
    return out
def foil(parent,loc=(0,0,0),gap=48):                                 # board corner of the bottom pattern sits at 0,0. Top pattern is beside it.
    e=E('foil',parent,loc); c=bpy.data.curves.new('foil','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.06
    def poly(pts):
        s=c.splines.new('POLY'); s.points.add(len(pts)-1)
        for q,(a,b) in zip(s.points,pts): q.co=(a,b,0,1)
        s.use_cyclic_u=True
    poly([(-56,-62),(112,-62),(112,72),(-56,72)])
    for p in PASTE['b']: poly(p)
    for p in PASTE['f']: poly([(a+gap,b) for a,b in p])
    o=bpy.data.objects.new('foilo',c); sc.collection.objects.link(o); o.parent=e; o.location=(0,0,.07); c.materials.append(FOIL); return e
def blade(n='blade'):                                                # edge at 0,0,0; top leans toward -y, the way it is pulled (45 degrees), paste rolls ahead of it
    e=E(n,root); t=E(n+'t',e); t.rotation_euler=(math.radians(45),0,0); box('bl',-16,16,-.35,.35,0,26,BLADE,t,.1); box('bh',-9,9,-4,4,24,70,HANDL,t,3); return e
def jar(n,x,y,col,a,b):
    e=E(n,root,(x,y,0)); cyl('jb',17,0,30,PLAST,e); cyl('jl',18,30,40,mat(n+'c',col,.4),e); cyl('jp',15,40,40.2,LABEL,e); text('ja',a,7.5 if len(a)<7 else 6.2,CAV,e,(0,3.5,40.3),(0,0,0),.05); text('jt',b,5.4,CAV,e,(0,-5.5,40.3),(0,0,0),.05)
    text('jf',a,5.2 if len(a)<7 else 4.4,CAV,e,(0,-17.6,17),(90,0,0),.05); return e
def magnifier(n='mag'):
    e=E(n,root); lathe('mr',[(8.6,-.8),(9.8,-.8),(9.8,.8),(8.6,.8)],CHROME,e); box('mh',-1.6,1.6,-38,-9.6,-1.2,1.2,BLACK,e,.8); lathe('mgl',[(0,0),(8.6,0),(8.6,.1),(0,.1)],glass('mgls',(.93,.97,1),.05),e,closed=False); return e
def cloth(n='cloth'): e=E(n,root); box('cl',-11,11,-8,8,0,3.2,CLOTH,e,1.4); return e
def tweezers(n='tw',gap=1.6):                                        # tips at 0,0,0, body going up and back; gap = opening at the tips
    e=E(n,root); T={}
    for s in (-1,1):
        a=E(n+str(s),e); T[s]=a; me=bpy.data.meshes.new('twm'); pts=[(0,.35),(12,.8),(40,3.2),(95,4.2),(110,4.2)]; v=[]
        for z,w in pts:
            off=s*(gap/2+z*.055*(1 if z<60 else 1-(z-60)/50*.75)+.0); v+=[(off,-w,z),(off+s*.7,-w,z),(off+s*.7,w,z),(off,w,z)]
        f=[(0,1,2,3),tuple(range(len(v)-4,len(v)))]+[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for i in range(len(pts)-1) for j in range(4)]; me.from_pydata(v,[],f); obj('tw',me,STEEL,a)
    return e
# ---- heating ----
def fillet(par,x,s,w=1.2,h=.34,l=.34,m=None):                        # solder climbing the end of a part; s=+1/-1 end
    me=bpy.data.meshes.new('fil'); N=7; pr=[(l*(k/(N-1)),h*(1-k/(N-1))**2.1) for k in range(N)]; v=[]
    for yy in (-w/2,w/2): v+=[(0,yy,0)]+[(s*a,yy,b) for a,b in pr]
    k=N+1; f=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
    me.from_pydata(v,[],f); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); return obj('fil',me,m or SOL,par,0,smooth=False,loc=(x,0,0))
def fillets(e,kind):
    if kind=='fet': return []
    q=1.28 if kind=='dio' else 1.0; return [fillet(e,s*q,s,.5 if kind=='dio' else 1.2,.14 if kind=='dio' else .34,.3) for s in (-1,1)]
def grow(o,t0,t1): 
    for t,v in ((0,.02),(t0,.02),(t1,1)): o.scale=(1,1,v); o.keyframe_insert('scale',frame=F(t))
DARK=mat('dark',(.03,.032,.036),.55); HOTP=mat('hotp',(.09,.09,.095),.38,metal=.6); REDC=mat('redc',(.85,.05,.03),.35,emit=.7); WHT2=mat('wht2',(.88,.89,.9),.6)
def hotplate(par=root,loc=(0,0,0)):                                  # top surface at z=40
    e=E('hot',par,loc); box('hb',-80,80,-70,62,4,34,PLAST,e,4); box('ht',-62,62,-44,56,34,40,HOTP,e,1.5); 
    for x in (-66,66): cyl('hf',7,0,5,BLACK,e,(x,-54,0)); cyl('hf',7,0,5,BLACK,e,(x,48,0))
    # front as on Robert's own plate (photo of 24 Dec 2026): digital display in a blue frame, SET and ENT on the left, up and down on the right. No knob.
    kn=E('panel',e,(20,-70,19)); BLU=mat('hblu',(.03,.17,.42),.4); led=mat('hled',(.9,.08,.02),.4,emit=2.5); box('hp1',-44,44,-.8,.2,-13,13,BLU,kn,.3); box('hp2',-44,44,-1.1,-.7,-10.6,10.6,DARK,kn,.1)
    for x,z,w in ((-34,4.6,'SET'),(-34,-4.6,'ENT'),(34,4.6,'+'),(34,-4.6,'-')):
        o=cyl('hbt',3.9,0,.7,BLU,kn,(x,-1.0,z)); o.rotation_euler=(math.radians(90),0,0); d=1 if w=='+' else -1
        if len(w)==3: text('hbx',w,2.9,WHT2,kn,(x,-1.85,z),(90,0,0),.05)
        else: q=lathe('hbu',[(0,-1.4),(2.1,-1.4),(0,2.0)],WHT2,kn,(x,-1.8,z),3,False); q.scale=(1,.05,d)
    text('hps','\u00b0C',4,WHT2,kn,(23,-1.2,5.5),(90,0,0),.05); return e,kn,led
def readout(kn,led,*ks):                                             # display digits: (time, text), each shown until the next; '' = off
    for k,(t,w) in enumerate(ks):
        if not w: continue
        o=text('hrd',w,15,led,kn,(0,-1.25,-.6),(90,0,0),.05); show(o,0,k==0 and t<=0); show(o,t,True)
        if k+1<len(ks): show(o,ks[k+1][0],False)
def gauge(par,loc,marks):                                            # thermometer: 0.22 mm per degree, marks = [(temp, text)]
    e=E('gauge',par,loc); e.scale=(.5,.5,.5); box('gb',-9,34,.6,2.2,-6,62,WHT2,e,1.5); box('gt',-3.2,3.2,-.6,.7,0,59,DARK,e,1.5); r=E('gr',e); box('gc',-2.2,2.2,-1.1,-.5,0,1,REDC,r,0)
    q_=sorted(t for t,_ in marks); gap=min([(v-u)*.22 for u,v in zip(q_,q_[1:])]+[99])             # close marks get smaller figures, so they never print over each other
    for t,s in marks: box('gm',4,8,-.2,.7,t*.22-.35,t*.22+.35,CAV,e,0); text('gx',s,min(7.4 if len(s)<6 else 6,gap*1.12),CAV,e,(21,.5,t*.22),(90,0,0),.05)
    return e,r
def heat(r,*ks):
    for t,v in ks: r.scale=(1,1,max(1,v*.22)); r.keyframe_insert('scale',frame=F(t))
def wisps(par,t0,t1,n=6):
    m=glass('wis',(.97,.97,.98),.0); nt=m.node_tree; [setattr(x.inputs[0],'default_value',.10) for x in nt.nodes if x.type=='MIX_SHADER']; [x.inputs['Base Color'].__setattr__('default_value',(.9,.9,.92,1)) for x in nt.nodes if x.type=='BSDF_PRINCIPLED']
    for i in range(n):
        c=bpy.data.curves.new('wi','CURVE'); c.dimensions='3D'; c.bevel_depth=.9+.3*(i%3); s=c.splines.new('NURBS'); s.points.add(9); c.materials.append(m)
        for k,p in enumerate(s.points): p.co=(2.6*math.sin(k*.9+i*2),1.8*math.cos(k*.7+i),k*6,1); p.radius=.3+k*.22
        o=bpy.data.objects.new('wisp',c); sc.collection.objects.link(o); o.parent=par; x,y=(-7+i*2.8),(-6+((i*5)%12)); show(o,0,False); show(o,t0+i*.35,True); show(o,t1,False)
        for t,z,q in ((t0+i*.35,0,.15),(t0+i*.35+2.4,14,1.0),(t1,34,1.35)): o.location=(x,y,z); o.scale=(1,1,q); o.keyframe_insert('location',frame=F(t)); o.keyframe_insert('scale',frame=F(t))
def flat_tweezers(tilt=14):                                          # grips an edge from the front: tips at 0,0,0, body toward -y and up
    e=E('twz',root); i=E('twi',e); i.rotation_euler=(math.radians(-tilt),0,0); t=tweezers(); t.scale=(1,.8,.6); t.parent=i; t.rotation_euler=(0,math.radians(90),math.radians(-90)); return e
def bake(o,cut):                                                     # apply the cuts, then remove the cutting shapes so they can never show
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    for q in [q for q in bpy.data.objects if q.name.split('.')[0] in cut]: bpy.data.objects.remove(q,do_unlink=True)
def open_plate(loc):                                                 # hardware/board_carrier_open.scad: shelves 1.2 mm wide each side of an open window
    e=E('oplate',root,loc); global pb; keep=pb; pb=box('opb',0,PLX,0,PLY,0,3.4,PLM,e,0); cutter(box('oc1',cx-9.025,cx+9.025,cy-10.65,cy+10.65,2.2,6,PLM,e,0)); cutter(box('oc2',cx-7.65,cx+7.65,cy-10.65,cy+10.65,-2,6.1,PLM,e,0))
    for s_ in (-1,1): cutter(cyl('oc3',3.5,-2.1,6.2,PLM,e,(cx,cy+s_*10.65,0),48))
    bake(pb,('oc1','oc2','oc3')); pb=keep; text('op1','SIDE TWO - OPEN',5.4,INK,e,(cx,PLY-6,3.42),(0,0,0),.01); text('op2','NOT FOR REFLOW',5,INK,e,(cx,7,3.42),(0,0,0),.01); return e
def both(par,loc=(0,0,0),top=True,solder=True):                      # board top side up with the 20 finished parts underneath
    e=board('btop',par,loc,face='top'); u=E('under',e,(BW,0,-1.2)); u.rotation_euler=(0,math.pi,0); me=[o for o in e.children if o.name.startswith('bface')]
    f=board('bunder',e,(BW,0,-1.2)); f.rotation_euler=(0,math.pi,0)
    for o in list(f.children):
        if o.name.startswith('bcore'): bpy.data.objects.remove(o,do_unlink=True)
    SH=mat('shiny',(.80,.81,.83),.18,metal=1); deposits(u,'b',.1,SH)
    for n in [j[0] for j in JOB]:
        p=place(u,n,dz=.08)
        for q in fillets(p,JP[n][1]): q.data.materials.clear(); q.data.materials.append(SH)
    return e
