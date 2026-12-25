# sheet.py FOLDER [crosshair]: one contact sheet of every test picture
import glob,sys,os
from PIL import Image,ImageDraw
F=sorted(f for f in glob.glob(sys.argv[1]+'/*_*.jpg')); im=Image.new('RGB',(1920,360*((len(F)+2)//3)))
for i,f in enumerate(F):
    a=Image.open(f).resize((640,360)); d=ImageDraw.Draw(a); d.rectangle([0,344,150,360],fill='black'); d.text((4,347),os.path.basename(f),fill='white')
    if len(sys.argv)>2: d.line([320,0,320,360],fill='red'); d.line([0,180,640,180],fill='red')
    im.paste(a,((i%3)*640,(i//3)*360))
im.save(sys.argv[1]+'/sheet1.jpg',quality=88); print(len(F),'pictures')
