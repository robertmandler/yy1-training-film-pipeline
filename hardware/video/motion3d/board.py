# Small plate, black positioning strip, blank board (bottom side up) and its 20 parts. exec() after extras.py.
# Plate: hardware/board_carrier.scad. Board face: BOARD_BOTTOM_SIDE_UP.png. Parts: YY1_BOTTOM_1ST.csv. How it is held: NeoDen manual photo.
import csv
for o in [q for q in bpy.data.objects if q.name.split('.')[0]=='originL']: bpy.data.objects.remove(o,do_unlink=True)
LZ=ZT+.7; box('oled',-9,214,26.6,34,LZ-3,LZ,ALU,bevel=.2); box('oend',-9,.8,26.6,34,LZ,ZT+3.2,ALU,bevel=.3)      # ledge, and its left end
PLX,PLY,PLT=80,70,2.5; BW,BH=17.75,21.0; HOMEP=(1,26.7,LZ); PLM=mat('plate',(.045,.085,.20),.55); INK=mat('ink',(.80,.82,.85),.6)
PLATE=E('plate',root,HOMEP); pb=box('pbody',0,PLX,0,PLY,0,PLT,PLM,PLATE,0)
def cutter(o):
    o.hide_render=True; o.hide_viewport=False; o.display_type='WIRE'; m=pb.modifiers.new('cut','BOOLEAN'); m.operation='DIFFERENCE'; m.object=o; m.solver='EXACT'
cx,cy=PLX/2,PLY/2; cutter(box('cutp',cx-9.025,cx+9.025,cy-10.65,cy+10.65,PLT-1.2,PLT+2,PLM,PLATE,0))
for s_ in (-1,1): cutter(cyl('cutn',3.5,PLT-1.19,PLT+2.1,PLM,PLATE,(cx,cy+s_*10.65,0),48))
for a in ((1,9,1,3),(1.001,3,1.001,9)): cutter(box('cutd',*a,PLT-1.0,PLT+2,PLM,PLATE,0))
text('pt1','PASTE + PLACE',5.6,INK,PLATE,(cx,PLY-6,PLT+.02),(0,0,0),.01); text('pt2','NOT FOR REFLOW',5,INK,PLATE,(cx,7,PLT+.02),(0,0,0),.01)
def board(n='board',parent=PLATE,loc=(cx-BW/2,cy-BH/2,PLT),face='bottom'):        # origin = front left corner, top face at z=0
    e=E(n,parent,loc); box('bcore',0,BW,0,BH,-1.2,-.02,mat('fr4',(.05,.16,.09),.5),e,.05)
    me=bpy.data.meshes.new('bface'); me.from_pydata([(0,0,0),(BW,0,0),(BW,BH,0),(0,BH,0)],[],[(0,1,2,3)]); u=me.uv_layers.new()
    for l,c in zip(u.data,((0,0),(1,0),(1,1),(0,1))): l.uv=c
    m=bpy.data.materials.new('bf'+face); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(K,'tex','board_'+face+'.png'),check_existing=True); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.38; obj('bface',me,m,e); return e
BX,BY,BT=HOMEP[0]+cx-BW/2,HOMEP[1]+cy-BH/2,HOMEP[2]+PLT
STP=E('pstrip',root,(-6,92,0)); box('ps1',0,122,0,5.0,0,LZ,SLATE,STP,.5); box('ps2',0,122,5.0,9,0,LZ+PLT+1.2,SLATE,STP,.5); box('ps3',84,112,9,20,0,15,SLATE,STP,1); cyl('ps4',3.4,15,20,SLATE,STP,(98,14.5,0))
TIN=mat('tin',(.62,.63,.65),.3,metal=.9); CER=mat('cer',(.80,.80,.78),.5); TAN=mat('tan',(.55,.40,.26),.5); MARK=mat('mark',(.05,.45,.12),.5); STRI=mat('stri',(.82,.82,.80),.5)
THK=dict(res=.55,cap=.85,dio=1.0,fet=1.0,red=.8,white=.8)
def part_(kind,parent,loc=(0,0,0),rot=0):                            # rot=0: as it sits when CSV side of the board is seen, long way left to right
    e=E('P'+kind,parent,loc); e.rotation_euler[2]=math.radians(rot)
    if kind in ('res','cap'):
        h=THK[kind]; box('b',-.75,.75,-.62,.62,.02,h,CER if kind=='res' else TAN,e,.03)
        if kind=='res': box('t',-.68,.68,-.6,.6,h-.01,h+.03,BLACK,e,.01)
        for s in (-1,1): box('e',*sorted((s*.62,s*1.0)),-.63,.63,0,h+.02,TIN,e,.04)
    if kind=='dio':
        box('b',-.85,.85,-.63,.63,.1,1.0,BLACK,e,.07); box('s',-.72,-.45,-.632,.632,.3,1.005,STRI,e,.0)
        for s in (-1,1): box('l',*sorted((s*.8,s*1.28)),-.16,.16,0,.14,TIN,e,.02)
    if kind=='fet':
        box('b',-1.45,1.45,-.65,.65,.05,1.0,BLACK,e,.07)
        for x,s in ((-.95,-1),(.95,-1),(0,1)): box('l',x-.2,x+.2,*sorted((s*.6,s*1.2)),0,.13,TIN,e,.02)
    if kind in ('red','white','green'):
        box('b',-1,1,-.62,.62,0,.32,LEDB,e,.03); box('n',-.64,.64,-.6,.6,.32,.8,LENS if kind=='red' else GLENS if kind=='green' else WLENS,e,.09); box('m',-.98,-.74,-.6,.6,.325,.37,MARK,e,.0)
        for s in (-1,1): box('g',*sorted((s*.70,s*1.02)),-.63,.63,-.01,.33,GOLD,e,.03)
    return e
KIND={1:'res',2:'cap',3:'dio',57:'fet',61:'red',62:'white'}; JOB=[]
for r_ in list(csv.reader(open(os.path.join(K,'..','..','YY1_JOB','YY1_BOTTOM_1ST.csv'),encoding='utf-8-sig')))[12:]:
    if len(r_)>8 and r_[3]:
        k_=KIND[int(r_[7])]; a_=float(r_[5]); JOB.append((r_[0],k_,float(r_[3]),float(r_[4]),0 if k_!='cap' and not(k_=='dio' and a_==180) else 180 if k_=='dio' else 90,int(r_[6]),int(r_[7])))
assert len(JOB)==20,len(JOB)
JP={j[0]:j for j in JOB}
def place(parent,name,dx=0,dy=0,dz=0,da=0): n,k,x,y,a,h_,f_=JP[name]; return part_(k,parent,(x+dx,y+dy,dz),a+da)
def bp(n): return (BX+JP[n][2],BY+JP[n][3])
STK=mat('stk',(.93,.90,.74),.75); STK.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.17; STK.surface_render_method='BLENDED'
def sticky(parent): o=box('stky',.6,BW-.6,.4,BH-.4,.02,.10,STK,parent,0); return o
def corner(x,y,dx=0,dy=0): return lambda:(BX+x+dx,BY+y+dy,BT)

TOPJ=[(r_[0],float(r_[3]),float(r_[4]),float(r_[5])) for r_ in list(csv.reader(open(os.path.join(K,'..','..','YY1_JOB','YY1_TOP.csv'),encoding='utf-8-sig')))[12:] if len(r_)>8 and r_[3]]
assert len(TOPJ)==18,len(TOPJ)
GLENS=mat('glens',(.10,.62,.18),.12,coat=1)
def place_top(parent,dz=.1):                                         # the 18 parts of side two, on a board shown top side up
    out={}
    for n,x,y,a in TOPJ:
        if n=='U1':
            e=E('PU1',parent,(x,y,dz)); box('b',-2,2,-2,2,.02,.9,BLACK,e,.06); cyl('d',.28,.9,.915,STRI,e,(-1.45,1.45,0),24)
            for i in range(6):
                for s in (-1,1): box('l',-1.25+i*.5-.12,-1.25+i*.5+.12,*sorted((s*1.7,s*2.03)),0,.2,TIN,e,0); box('l',*sorted((s*1.7,s*2.03)),-1.25+i*.5-.12,-1.25+i*.5+.12,0,.2,TIN,e,0)
        else: e=part_('green' if n=='G-LED' else 'red' if n.endswith('LED') else 'cap' if n[0]=='C' else 'res',parent,(x,y,dz),90 if abs(a)==90 else a)
        out[n]=e
    return out
