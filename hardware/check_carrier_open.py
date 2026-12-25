"""Does any bottom part touch the plate? Checks the printed shape (STL) against the
board's own pad file and the makers' maximum sizes. usage: check_carrier_open.py <stl>"""
import re,sys,csv,trimesh
from shapely.geometry import Polygon,box
from shapely.affinity import translate,rotate,scale
from shapely.ops import unary_union
stl=sys.argv[1]; G='gerbers/imu-plus-motor-driver-2-'
m=trimesh.load(stl); T=m.bounds[1][2]; SEAT=T-1.20; print(stl.split('/')[-1],'watertight',m.is_watertight,'thickness %.2f'%T)
def solid(z):
    s=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
    if s is None: return Polygon()
    p,M=s.to_2D(); g=unary_union(p.polygons_full); 
    from shapely.affinity import affine_transform as A
    return A(g,[M[0,0],M[0,1],M[1,0],M[1,1],M[0,3],M[1,3]])
# x and y sizes are the makers' maximums, same datasheets as the heights (see board_carrier_open.scad):
# D: He 2.70 x D 1.40. Q: D 3.00 and E1 2.55, taken as 3.0 square. H,T: length 2.0+0.2; width 1.25 has NO
# tolerance on the drawing, 0.10 assumed. C: 2.00+0.10 x 1.25+0.10. R: 2.00+0.10 x 1.25+0.10.
# Turned to suit THIS board's rotations by hand; the Rotation column is not read. Do not reuse on another board.
H={'D':(1.20,2.7,1.4),'Q':(1.15,3.0,3.0),'H':(1.0,2.2,1.35),'T':(1.0,2.2,1.35),'C':(.95,1.35,2.1),'R':(.60,2.1,1.35)}   # height, x, y (max)
parts=[]
for r in csv.DictReader(open('gerbers/pick_and_place.csv',encoding='utf-8-sig')):
    d=' '.join(r['Designator'].split())
    if r['Layer']!='Bottom' or d=='J1': continue
    h,w,l=H[d[0]]; x,y=(float(r[k].replace('mm','')) for k in ('Mid X','Mid Y')); parts.append((d,h+.10,box(x-w/2,y-l/2,x+w/2,y+l/2)))
t=open(G+'b_paste.gbr').read(); mac={k:Polygon([(float(a),float(b)) for a,b in zip(v.split(',')[3::2],v.split(',')[4::2])]) for k,v in re.findall(r'%AM(\w+)\*\s*([^%]*?),\$1\*%',t.replace('\n',''))}
ap={a:(n,float(v.split('X')[0] or 0)) for a,n,v in re.findall(r'%ADD(\d+)(FreePoly\d+),([^*]*)\*%',t)}
E=[tuple(int(v)/1e6 for v in c) for c in re.findall(r'^X(-?\d+)Y(-?\d+)D0[12]\*$',open(G+'edge_cuts.gbr').read(),re.M)]
xs,ys=[p[0] for p in E],[p[1] for p in E]; print('board outline %.2f x %.2f'%(max(xs)-min(xs),max(ys)-min(ys)))
pads=[];cur=None
for l in t.splitlines():
    a=re.match(r'^D(\d+)\*$',l); f=re.match(r'^X(-?\d+)Y(-?\d+)D0?3\*$',l)
    if a: cur=ap.get(a[1])
    if f and cur: pads.append(translate(rotate(mac[cur[0]],cur[1],origin=(0,0)),int(f[1])/1e6,int(f[2])/1e6))
# pad file and board outline share one origin; the part list is measured from the board centre
def arcfree(v): return (min(v)+max(v))/2
D=open(G[:-1]+'.drl').read().split('T4\n')[1]; hx=[float(a) for a in re.findall(r'^X(-?[\d.]+)Y',D,re.M)]
ox=arcfree(hx); bx=unary_union(pads).bounds; pb=unary_union([q[2] for q in parts]).bounds
oxp,oy=(bx[0]+bx[2]-pb[0]-pb[2])/2,(bx[1]+bx[3]-pb[1]-pb[3])/2
print('board centre in x: from header holes %.3f, from pads %.3f'%(ox,oxp)); assert abs(ox-oxp)<.02
pads=[translate(p,-ox,-oy) for p in pads]
print(len(parts),'parts,',len(pads),'pads; pads not under a part:',sum(not any(p.intersects(q[2]) for q in parts) for p in pads))
worst=9;wp=9;hits=set()
for mir in (1,-1):
  for dx in (-.15,0,.15):
    for dy in (-.15,0,.15):
      mv=lambda g: translate(scale(g,mir,1,origin=(0,0)),dx,dy)
      seat=solid(SEAT-.02)
      for p in pads:
          worst=min(worst,mv(p).distance(seat))
          if mv(p).intersects(seat): hits.add('pad')
      for d,h,g in parts:
          for z in (SEAT-.02,SEAT-h/2,SEAT-h+.01):
              if z>0:
                s=solid(z); worst=min(worst,mv(g).distance(s)); wp=min(wp,mv(g).distance(s))
                if mv(g).intersects(s): hits.add(d)
              else: hits.add(d+' pokes out below')
B=box(-8.875,-10.5,8.875,10.5); c=min(translate(B,dx,0).intersection(solid(SEAT-.02)).area for dx in (-.15,.15))
print('closest part BODY gets sideways: %.2f mm'%wp); print('closest any part or pad gets to plastic, sideways: %.2f mm'%worst); print('room under tallest part: %.2f mm'%(SEAT-max(p[1] for p in parts)))
print('board resting on %.0f sq mm'%c); print('RESULT:','FAIL, touches: '+', '.join(sorted(hits)) if hits else 'PASS, nothing touches')
