# Draws one 4 x 8 mm piece of each tape for reels.py. Run once with normal python in this folder.
import os; K='.'
from PIL import Image as _I, ImageDraw as _D
TEX=os.path.join(K,'tex'); os.makedirs(TEX,exist_ok=True)
def _tile(kind):                                    # one 4 x 8 mm piece of tape, holes at the back edge (top of the picture)
    p=os.path.join(TEX,kind+'.png'); q=80; im=_I.new('RGB',(4*q,8*q),(222,218,206) if kind!='dio' else (40,40,44)); d=_D.Draw(im)
    d.ellipse([(0-.75)*q,(1.75-.75)*q,(.75)*q,(1.75+.75)*q],fill=(14,14,16)); d.ellipse([(4-.75)*q,(1.75-.75)*q,(4.75)*q,(1.75+.75)*q],fill=(14,14,16))
    cx,cy=2,5.25; w,h=(.85,1.25) if kind!='dio' else (.85,1.5); d.rectangle([(cx-w)*q,(cy-h)*q,(cx+w)*q,(cy+h)*q],fill=(120,112,98) if kind!='dio' else (18,18,20))
    b=lambda x0,y0,x1,y1,c: d.rectangle([(cx+x0)*q,(cy+y0)*q,(cx+x1)*q,(cy+y1)*q],fill=c)
    if kind=='res': b(-.62,-1,.62,1,(225,225,225)); b(-.62,-.62,.62,.62,(20,20,24))
    if kind=='cap': b(-.62,-1,.62,1,(205,205,205)); b(-.62,-.55,.62,.55,(176,128,84))
    if kind=='dio': b(-.3,-1.3,.3,1.3,(190,190,190)); b(-.65,-.88,.65,.88,(46,46,50)); b(-.65,-.78,.65,-.52,(215,215,215))
    im.save(p); return p
for k in ('res','cap','dio'): _tile(k)
