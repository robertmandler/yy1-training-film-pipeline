# say_sheet.py FOLDER   Sheets of the draft_all.py pictures with the spoken sentence printed under each one. Reports any sentence with no picture.
import json,sys,os,textwrap
from PIL import Image,ImageDraw,ImageFont
d=sys.argv[1]; N=json.load(open(d+'/say.json')); f=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17); K=[k for k in N if os.path.exists(f'{d}/{k}')]; print(d[-4:],'sentences',len(N),'missing pictures',[k for k in N if k not in K])
for p in range(0,len(K),12):
    q=K[p:p+12]; im=Image.new('RGB',(1920,430*((len(q)+2)//3)),'white'); g=ImageDraw.Draw(im)
    for i,k in enumerate(q):
        x,y=i%3*640,i//3*430; im.paste(Image.open(f'{d}/{k}').convert('RGB').resize((640,360)),(x,y)); g.text((x+6,y+362),k[:-4]+': '+'\n'.join(textwrap.wrap(N[k],78))[:240],font=f,fill='black')
    im.save(f'{d}/say{p//12+1}.png' if False else f'{d}/say{p//12+1}.jpeg',quality=88)
