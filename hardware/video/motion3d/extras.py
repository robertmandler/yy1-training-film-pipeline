# Parts added for chapters 2 to 5. exec() after story.py. (machine.py stays frozen while a render runs)
# peeler rollers, one long ribbed roller each side
ROLL={}
for s_,xo in (('L',X0-38),('R',X1+38)):
    e=E('roll'+s_,root,(xo,Y0+36,24)); e.rotation_euler=(math.radians(-90),0,0); ROLL[s_]=E('spin'+s_,e)
    cyl('rb',8,0,Y1-Y0-100,PLAST,ROLL[s_],seg=32)
    for i in range(10): a=i*math.pi/5; b_=box('rr',7.4,10,-1,1,2,Y1-Y0-102,BODYW if i%2 else SLATE,ROLL[s_],.2); b_.rotation_euler=(0,0,a)
def spin(side,t0,t1,turns):
    o=ROLL[side]; o.rotation_euler[2]=0; o.keyframe_insert('rotation_euler',index=2,frame=F(t0)); o.rotation_euler[2]=turns*2*math.pi; o.keyframe_insert('rotation_euler',index=2,frame=F(t1)); LIN.add(o.name)
# needle pin that really travels
PIN=E('pinE',fix); box('pinb',-18.15,-17.35,-3.55,-2.85,2.6,40,CHROME,PIN,.1)
NDX,NDY=-17.75,-3.2
def snap(t,depth=22.4,hold=.10):
    for q,z in ((t-.02,0),(t+.05,-depth),(t+.05+hold,-depth),(t+.05+hold+.12,0)): PIN.location[2]=z; PIN.keyframe_insert('location',index=2,frame=F(q))
# small screens light up
CAMV=[o for o in bpy.data.objects if o.name.split('.')[0]=='cd']
# nozzles that can be taken off: hide the built-in ones and fit loose ones to the heads
def fit(head,noz,bore):
    for q in [noz.children[0]]+list(noz.children[0].children_recursive): q.hide_render=True
    n=loose_nozzle('fit'+head.name,head,(0,0,0),bore); return n
# move the up-looking camera toward the rail so the marking paper has room beside it
def paper_place():
    for o in bpy.data.objects:
        if o.parent is root and o.name.split('.')[0] in ('upb','uppcb','uph','uled','uplens'): o.location.x-=24
    return (UPC[0]-24,UPC[1])
def cam_shot(t0,t1,lens=58): return (t0,lens,0,None,[(t0,'cam',0),(t1,'cam',0)])
# MOSFETs in tape: single leg faces the round holes (Vishay doc 72720 and Alpha & Omega SOT23 tape drawing). kit.py had it backwards.
def strips():
    make_strip(0,'white',name='w62'); st,ps=make_strip(-14,'fet',name='q57')
    for p in ps: p.rotation_euler[2]=math.pi
# a white gloved fingertip, tip at 0,0,0, finger going up local z
def fingertip(n='fing'):
    e=E(n,root); lathe('fg',[(0,0),(3,.7),(5.4,2.6),(6.9,5.6),(7.4,9),(7.5,26),(7.9,30),(7.7,60),(0,60)],mat('glove',(.80,.80,.78),.9,noise=9),e,closed=False); return e
