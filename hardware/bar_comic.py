# -*- coding: utf-8 -*-
"""Yellow bars on the public film's pieces where the plan changed on 22 Dec 2026.  Written 24 Dec 2026.
   python bar_comic.py specs                 refresh video/comic/bars/times.json from comic/src/specs.js (after a --no-render of the films)
   python bar_comic.py look OUT.png NAME...  one still per barred scene
   python bar_comic.py make NAME...          writes video/comic/<name>_barred_2026-12-24.mp4, never over an old file
Encoded with Remotion's own settings: the stream header (avcC) comes out byte for byte the same, so the pieces still join without re-encoding."""
import json,os,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
def avcc(f):
    b=open(f,'rb').read(2**25)+open(f,'rb').read()[-2**25:]; i=b.find(b'avcC'); return b[i+4:i-4+int.from_bytes(b[i-4:i],'big')]
H=os.path.dirname(os.path.abspath(__file__)); V=H+'/video/comic'; B=V+'/bars'; os.makedirs(B,exist_ok=True); D='_corrected_2026-12-24'
N9='CORRECTED.  Strip lanes have no number on the machine.  Put your own label on.  Nine are used: 53, and 55 to 62.'
NUM='CORRECTED.  Strip lanes have no number on the machine.  Put your own label on this lane.  The drawing is only a sketch.'
TRAY={57:'FRONT',62:'MIDDLE',61:'BACK'}
TRAY={k:f"CHANGED 22 Dec 2026.  This strip is now in NeoDen's blue 3-lane tray, in the {v} lane.  The screen steps are the same." for k,v in TRAY.items()}
OLD54='OLD.  Do not load this lane.  Since 22 Dec 2026 the diodes are on reel feeder 3.'
MAG='IN DOUBT since 23 Dec 2026.  The magnet strip is not fitted or proven yet.  Measure your own board before you trust a height.'
TOPN='This is about the TOP side, which runs second.  The BOTTOM side runs first and never changes a nozzle.'
HAND='CHANGED 22 Dec 2026.  The machine places these twenty parts now, and it places them FIRST.  Only J1 is soldered by hand.'
WIRE='CHANGED.  The first side now gets SAC305 paste, which melts at 217 C.  The wire rule still stands: low melt wire, no lead.'
RUN='CHANGED 22 Dec 2026.  Run YY1_BOTTOM_1ST first: 20 parts, 6 feeders.  Then YY1_TOP: 18 parts, 9 feeders.'
N9S='CORRECTED.  Not the first strip lane.  Strip lanes have no number on the machine: label your own.  Nine are used: 53, 55 to 62.'
W12='THIS PART NEEDS A WIDER LANE:  the 12 mm lane of the NeoDen 12+16 tray.  Never an 8 mm one.'
# a scene may also be given as (first frame, last frame + 1): the standalone cuts have no timing file, so theirs were read off the picture
BARS={ # name: (source file, film id in the specs, {scene: words} or {'*': words})
 'lane53':('lane53_motion8','lane53',{(0,552):N9}),
 'lane55':('lane55_motion8','',{(2132,3169):NUM}),'lane56':('lane56_motion8','',{(0,1016):NUM}),
 'lane58':('lane58'+D,'',{(2987,4055):NUM}),'lane59':('lane59_motion8','',{(0,1037):NUM}),'lane60':('lane60_motion8','',{(0,1030):NUM}),
 'lane57':('lane57_motion8','',{'*':TRAY[57]}),'lane61':('lane61_motion8','',{'*':TRAY[61]}),'lane62':('lane62_motion8','',{'*':TRAY[62]}),
 'carrier':('carrier'+D,'carrier',{'magnet_one':MAG,'tape_before_heights':MAG}),
 'calibrate':('calibrate'+D,'calibrate',{'cal_order':MAG}),
 'pickheight':('pickheight'+D,'pickheight',{'tape_needle_first':'CHANGED 22 Dec 2026.  There are three reels now, so lanes 1, 2 and 3 all have a needle.','height_each':'CHANGED 22 Dec 2026.  The BOTTOM side runs first.  Set its six feeders first: 1, 2, 3, 57, 61 and 62.'}),
 'nozzles':('nozzles_v3','nozzles',{'nozzle_fit':'FOR THE BOTTOM SIDE, WHICH RUNS FIRST:  CN100 on head 1, CN140 on head 2.  No nozzle change.','station_empty':TOPN,'change_four':TOPN,'two_heads':TOPN,'one_today':TOPN}),
 'pasteboard':('pasteboard'+D,'pasteboard',{'paste_warm':'CHANGED 22 Dec 2026.  The first side gets SAC305 paste, which melts at 217 C.  This low melt paste is for the second side.','stencil_one_sheet':'CHANGED 22 Dec 2026.  The BOTTOM side is pasted first.  Use the bottom pattern first, and the top pattern second.'}),
 'runit':('runit'+D,'runit',{'tape_rehearsal':RUN,'read_the_filename':RUN,'let_it_run':'CHANGED 22 Dec 2026.  The bottom side runs first, and it has 20 parts.  The top side has 18.','hotplate_not_oven':'CHANGED 22 Dec 2026.  First side: SAC305 paste, melts at 217 C, peak 235 to 250 C.  The figures here are for the second side.'}),
 'sidetwo':('sidetwo'+D,'sidetwo',{'why_by_hand':HAND,'wire_choice':WIRE,'wire_never':WIRE,'not_the_carrier':HAND,'one_kind':HAND}),
 'makeitfly':('makeitfly_v2','makeitfly',{'first_flight':'CHANGED 22 Dec 2026.  The machine places all 38 parts now.  Only the battery connector is soldered by hand.'}),
 'lane54':('lane54_motion8','lane54',{'*':OLD54}),
 'lane53_solo':('lane53_solo','',{(0,552):N9}),'lane55_solo':('lane55_solo','',{(2132,2684):N9S}),'lane56_solo':('lane56_solo','',{(0,552):N9S}),
 'lane57_solo':('lane57_solo','',{'*':TRAY[57]}),'lane58_solo':('lane58_solo','',{(0,2592):W12,(2592,3144):N9S}),'lane59_solo':('lane59_solo','',{(0,552):N9S}),
 'lane60_solo':('lane60_solo','',{(0,541):N9S}),'lane61_solo':('lane61_solo','',{'*':TRAY[61]}),'lane62_solo':('lane62_solo','',{'*':TRAY[62]}),
}
F=lambda k:ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',k)
def bar(name,i,s):
    im=Image.new('RGBA',(1920,62),(255,196,20,255)); g=ImageDraw.Draw(im); k=32
    while g.textlength(s,font=F(k))>1870: k-=1
    assert k>=24,(k,s); g.rectangle([0,57,1920,62],fill=(17,17,17,255)); g.text((960,28),s,font=F(k),fill=(17,17,17,255),anchor='mm')
    p=f'{B}/{name}_{i}.png'; im.save(p); return p
def specs():
    t=open(H+'/../comic/src/specs.js',encoding='utf8').read(); d,_=json.JSONDecoder().raw_decode(t[t.index('['):]); f=B+'/times.json'
    J=json.load(open(f)) if os.path.exists(f) else {}
    for q in d:
        a=0; L=[]
        for s in q['scenes']: L.append([s['audio'].split('/')[-1].split('.')[1],a,a+s['durationInFrames']]); a+=s['durationInFrames']
        J[q['id']]=L
    json.dump(J,open(f,'w'),indent=0); print({k:v[-1][2] for k,v in J.items()})
def frames(f): return int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',f],capture_output=True,text=True,check=True).stdout.strip().strip(','))
def plan(n):
    src,fid,b=BARS[n]; f=f'{V}/{src}.mp4'; 
    if '*' in b: return f,[('*',0,frames(f),b['*'])]
    if isinstance(next(iter(b)),tuple): return f,[(k,k[0],k[1],x) for k,x in b.items()]
    T=json.load(open(B+'/times.json'))[fid]; assert frames(f)==T[-1][2],(n,frames(f),T[-1][2])
    ids=[x[0] for x in T]; assert all(k in ids for k in b),(n,ids); return f,[(k,x,y,b[k]) for k,x,y in T if k in b]
if __name__=='__main__':
    m,*A=sys.argv[1:]
    if m=='specs': specs()
    if m=='look':
        out,*A=A; ims=[]
        for n in A:
            f,P=plan(n)
            for i,(k,x,y,s) in enumerate(P):
                subprocess.run(['ffmpeg','-v','error','-ss',str((x+(y-x)*.4)/30),'-i',f,'-frames:v','1','-y',B+'/q.png'],check=True); im=Image.open(B+'/q.png').convert('RGB'); q=Image.open(bar(n,i,s)); im.paste(q.convert('RGB'),(0,0)); ims.append(im.resize((960,540)))
        S=Image.new('RGB',(1920,540*((len(ims)+1)//2))); [S.paste(z,((i%2)*960,(i//2)*540)) for i,z in enumerate(ims)]; S.save(out); print(len(ims),'barred scenes')
    if m=='make':
        for n in A:
            f,P=plan(n); o=f'{V}/{n}_barred_2026-12-24.mp4'; assert not os.path.exists(o),o
            c=['ffmpeg','-v','error','-i',f]; g=[]; p='0:v'
            for i,(k,x,y,s) in enumerate(P): c+=['-i',bar(n,i,s)]; g.append(f"[{p}][{i+1}:v]overlay=0:0:format=yuv420:enable='between(n,{x},{y-1})'[x{i}]"); p=f'x{i}'
            c+=['-filter_complex',';'.join(g),'-map',f'[{p}]','-map','0:a','-c:a','copy','-c:v','libx264','-pix_fmt','yuv420p','-video_track_timescale','90000','-crf','16','-movflags','+faststart',o]
            subprocess.run(c,check=True); assert frames(o)==frames(f) and len(avcc(f))>20 and avcc(o)==avcc(f),n; print('made',n,len(P),'bars',flush=True)
