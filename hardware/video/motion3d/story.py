# Shared by every chapter from 1 on. Chapter file sets D (its folder), STEP, then: exec story.py, build shots, exec story_end.py
import os,sys,json
K=os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() and os.path.basename(__file__)!='scene.py' else os.path.dirname(D)
for _f in ('kit.py','machine.py'): exec(compile(open(os.path.join(K,_f),encoding='utf-8').read(),_f,'exec'))
STEP=args[0]; mode=args[1]; words=json.load(open(os.path.join(D,STEP+'.words.json')))
def W(w,n=1):
    for t,d,x in words:
        if x.lower().strip('.,')==w:
            n-=1
            if n==0: return t
    raise SystemExit(f'{STEP}: word not spoken: {w}')
DUR=words[-1][0]+words[-1][1]+1.2; END=F(DUR); Z=PT; TOP=20
def put(o,path,t,v,i): getattr(o,path)[i]=v; o.keyframe_insert(path,index=i,frame=F(t))
def go(t0,t1,x,y): put(gan,'location',t0,go.x,0); put(gan,'location',t0,go.y,1); put(gan,'location',t1,x,0); put(gan,'location',t1,y,1); go.x,go.y=x,y
def down(o,t0,t1,h): put(o,'location',t0,down.h[o.name],2); put(o,'location',t1,h,2); down.h[o.name]=h
def start(x,y,h=TOP): go.x,go.y=x,y; gan.location[0]=x; gan.location[1]=y; put(gan,'location',0,x,0); put(gan,'location',0,y,1); put(h1,'location',0,h,2); put(h2,'location',0,TOP,2); down.h={'head1':h,'head2':TOP}
def mv(o,t,loc=None,rot=None):                    # key an object; rot in degrees
    if loc is not None: o.location=loc; o.keyframe_insert('location',frame=F(t))
    if rot is not None: o.rotation_euler=[math.radians(a) for a in rot]; o.keyframe_insert('rotation_euler',frame=F(t))
def show(o,t,vis):                                # hide or show a whole branch at a cut
    for q in [o]+list(o.children_recursive): q.hide_render=not vis; q.keyframe_insert('hide_render',frame=F(t))
def screen(t,on):
    b=TSCREEN.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; b.default_value=.9 if on else 0; b.keyframe_insert('default_value',frame=F(t))
CAMX=43.5; shots=[]; LIN=set(); TRACK={}          # TRACK: name -> function giving a point in mm, saved for labels
CNM=mat('cnm',(.018,.018,.02),.3)
def loose_nozzle(n,parent=root,loc=(0,0,0),bore=.9):    # tip at z=0; bore = radius of the tip's end
    e=E(n,parent,loc); lathe('cone',[(bore*.55,0),(bore,0),(bore+.05,.5),(1.75+max(0,bore-.9)*.4,5.2),(.5,5.2)],CNM,e); lathe('disk',[(.5,5),(5.4,5),(5.5,5.25),(5.4,5.7),(2.3,5.8),(2.1,6.5),(.5,6.5)],CNM,e); cyl('shank',1.55,5.8,13.2,CNM,e)
    c=bpy.data.curves.new('sp','CURVE'); c.dimensions='3D'; c.bevel_depth=.21; s=c.splines.new('POLY'); s.points.add(199)
    for i in range(200): s.points[i].co=(2.25*math.cos(i/199*10*math.pi),2.25*math.sin(i/199*10*math.pi),i/199*3.3,1)
    c.materials.append(STEEL); sp=bpy.data.objects.new('spring',c); sc.collection.objects.link(sp); sp.parent=e; sp.location=(0,0,5.9); lathe('coll',[(0,9.3),(2.75,9.3),(2.75,11.2),(0,11.2)],CNM,e,closed=False); return e
def strips(): make_strip(0,'white',name='w62'); make_strip(-14,'fet',name='q57')
