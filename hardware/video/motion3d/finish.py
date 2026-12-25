# labels + captions + voice -> mp4. Labels follow the 3D motion through track.json.
import json,os,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
T=json.load(open('track.json')); FPS=30; N=1530
B=lambda s:ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',s); R=lambda s:ImageFont.truetype('C:/Windows/Fonts/seguisb.ttf',s)
CAP=[(0.1,4.9,'Jog it down in small steps until the nozzle touches the top of the part.'),
(5.9,11.6,"NeoDen's own words for this are: let it just touch, or press down a little."),
(12.5,14.3,'Either of those is fine.'),
(15.1,18.0,'What is not fine is stopping short of the part,'),(18.2,21.2,'leaving a gap you cannot see and calling it done,'),
(21.4,26.5,'because the machine will then reach for every part on that lane from slightly too high,'),(26.6,28.9,'and come back with nothing but air.'),
(29.6,33.6,'Once it is touching, read the drop distance off the display.'),
(34.5,38.7,'On a strip lane it should land somewhere around twenty millimetres.'),
(39.6,43.0,'A long way outside that and the trouble is not the number,'),(43.2,45.3,'it is the seating or the nozzle.'),
(46.5,50.0,'Get it right, and the part comes up with the nozzle.')]
GREEN=(62,190,96); RED=(235,64,52); YEL=(255,205,60)
def fade(t,a,b,d=.18): return max(0,min(1,(t-a)/d,(b-t)/d))
def pill(d,x,y,s,col,al,f=None,anchor='l'):
    f=f or B(44); w=d.textlength(s,font=f); h=f.size+26; x0=x if anchor=='l' else x-w/2-22
    d.rounded_rectangle([x0,y-h/2,x0+w+44,y+h/2],14,fill=(14,16,20,int(215*al))); d.rounded_rectangle([x0,y-h/2,x0+9,y+h/2],4,fill=(*col,int(255*al)))
    d.text((x0+25,y),s,font=f,fill=(255,255,255,int(255*al)),anchor='lm')
def overlay(f):
    t=f/FPS; k=T[str(f)]; im=Image.new('RGBA',(1920,1080)); d=ImageDraw.Draw(im)
    a=fade(t,.2,5.4)
    if a>0: pill(d,70,90,'Lower it until it just touches',YEL,a,B(50))
    for a0,b0,s,c in ((9.0,10.1,'Just touching',GREEN),(10.55,12.4,'Pressed a little: the spring gives',GREEN),(12.5,14.9,'Both are fine',GREEN),(22.2,27.0,'Too high, every time',RED),(27.4,29.1,'Nothing but air',RED),(40.6,43.25,'Strip not seated',RED),(43.45,44.0,'Strip seated',GREEN),(44.15,45.0,'Nozzle not seated',RED),(45.2,46.3,'Nozzle seated',GREEN),(48.0,50.9,'Picked',GREEN)):
        a=fade(t,a0,b0,.12)
        if a>0: pill(d,70,90,s,c,a)
    a=fade(t,18.2,21.25)                      # the gap, drawn from the tracked tip and part
    if a>0:
        x=k['tip'][0]+185; y0,y1=k['tip'][1],k['part'][1]; c=(*RED,int(255*a))
        for y in (y0,y1): d.line([k['tip'][0]+70,y,x+20,y],fill=c,width=4)
        for y,s in ((y0,-1),(y1,1)): d.line([x,y+s*70,x,y+s*6],fill=c,width=6); d.polygon([(x-13,y+s*24),(x+13,y+s*24),(x,y+s*4)],fill=c)
        pill(d,x+45,y0-60,'The gap',RED,a)
    a=fade(t,30.5,39.3)                       # drop distance
    if a>0:
        x,yt=k['top']; yc=k['cur'][1]; x-=60; c=(*YEL,int(255*a))
        d.line([x-26,yt,k['tip'][0]-70,yt],fill=c,width=4); d.line([x,yt,x,yc],fill=c,width=6); d.line([x-26,yc,k['tip'][0]-20,yc],fill=c,width=4)
        if yc-yt>50: d.polygon([(x-13,yc-24),(x+13,yc-24),(x,yc-2)],fill=c)
        if t>32.4: pill(d,x-430,(yt+yc)/2,'Drop distance' if t<35.9 else 'About 20 mm',YEL,min(a,fade(t,32.4,35.9) if t<35.9 else fade(t,35.9,39.3)))
    for a0,b0,s in CAP:
        a=fade(t,a0,b0,.1)
        if a>0:
            fo=R(42); w=d.textlength(s,font=fo); d.rounded_rectangle([960-w/2-28,962,960+w/2+28,1032],12,fill=(14,16,20,int(205*a))); d.text((960,997),s,font=fo,fill=(255,255,255,int(255*a)),anchor='mm')
    d.text((1890,40),'3D illustration, not to exact scale',font=R(24),fill=(255,255,255,170),anchor='rm',stroke_width=1,stroke_fill=(0,0,0,120))
    return im
def frame(f,src='frames'):
    im=Image.open(f'{src}/{f:04d}.jpg').convert('RGBA'); return Image.alpha_composite(im,overlay(f)).convert('RGB')
if sys.argv[1]=='test':
    for f in map(int,sys.argv[3:]):
        p=f'frames/{f:04d}.jpg'
        im=Image.open(p).convert('RGBA') if os.path.exists(p) else Image.new('RGBA',(1920,1080),(120,115,108,255))
        Image.alpha_composite(im,overlay(f)).convert('RGB').save(f'{sys.argv[2]}/o_{f:04d}.jpg',quality=90)
else:
    out=sys.argv[2]
    p=subprocess.Popen(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-i','../comic/work/pickheight.jog_touch.mp3','-i','tail.mp3','-filter_complex','[2:a]adelay=46500:all=1[b];[1:a][b]amix=inputs=2:normalize=0:duration=longest,aresample=48000,loudnorm=I=-16:TP=-1.5,apad=whole_dur=51[a]','-map','0:v','-map','[a]','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-t','51','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(frame(f).tobytes())
    p.stdin.close(); sys.exit(p.wait())
