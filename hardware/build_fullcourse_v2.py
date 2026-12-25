# -*- coding: utf-8 -*-
"""Join the corrected public film (24 Dec 2026) under a NEW name.  fullcourse_v1.mp4, its list and its captions are never touched.
Lane 54 is left out on purpose: the diodes moved to reel feeder 3 on 22 Dec, and the reels piece now teaches them.
   python build_fullcourse_v2.py check | join"""
import io,os,subprocess,sys
import build_fullcourse as F
from bar_comic import avcc,frames
OUT=F.OUT; C='_corrected_2026-12-24'; B='_barred_2026-12-24'; NAME='fullcourse_v2'+C
LN=[(n,v) for n,v in F.LANES if n!=54]
ORDER=[('Start here: what this manual is','contents'+C,'contents'+C),('Part 1: the machine, cold start','coldstart'+C,'coldstart'+C),('Part 2: calibration, in order','calibrate'+B,'calibrate'+C),
 ('Part 3: the board carrier','carrier'+B,'carrier'+C),('Part 4: loading the three reels','reels'+C,'reels'+C)]
ORDER+=[('Lane %d: %s'%(n,v),'lane%d'%n+B,'lane58'+C if n==58 else 'lane%d_motion8'%n) for n,v in LN]
ORDER+=[('Part 4: the final check','traycheck'+C,'traycheck'+C),('Part 5: pick height','pickheight'+B,'pickheight'+C),('Part 6: nozzles, and where each lives','nozzles'+B,'nozzles_v3'),
 ('Part 7: paste and the board','pasteboard'+B,'pasteboard'+C),('Part 8: run it','runit'+B,'runit'+C),('Part 9: side two, by hand','sidetwo'+B,'sidetwo'+C),('Part 10: make it fly','makeitfly'+B,'makeitfly_v2'),
 ('Appendix: a part that did not land','missingpart'+C,'missingpart'+C)]
P=lambda f,e='.mp4':os.path.join(OUT,f+e)
def main(m):
    miss=[f+'.mp4' for _,f,_ in ORDER if not os.path.exists(P(f))]+[s+'.srt' for _,_,s in ORDER if not os.path.exists(P(s,'.srt'))]
    if miss: print('MISSING, nothing built:',*miss,sep='\n   '); return 1
    ref=None; seg=[]; t=0.
    for title,f,s in ORDER:
        sig=(F.probe(P(f),'stream=codec_name,width,height,r_frame_rate,time_base','v:0'),F.probe(P(f),'stream=codec_name,sample_rate,channels','a:0'),avcc(P(f)))
        ref=ref or sig; assert sig==ref,('stream differs',f); d=float(F.probe(P(f),'format=duration')[0])
        q=F.parse_srt(P(s,'.srt')); assert q and q[-1][1]<=d+.05 and d-q[-1][1]<20,('captions do not fit',f,q[-1][1],d)
        seg.append((title,f,s,t,d)); t+=d
    print(len(seg),'pieces, streams and headers identical,',F.hms(t))
    if m!='join': return 0
    dest=P(NAME); assert not os.path.exists(dest),dest
    lst=P(NAME+'_list','.txt'); io.open(lst,'w',encoding='utf-8').write(''.join("file '%s.mp4'\n"%f for _,f,_,_,_ in seg))
    meta=P(NAME+'_chapters','.txt'); io.open(meta,'w',encoding='utf-8').write(';FFMETADATA1\ntitle=Building the ESP-FLY on the NeoDen YY1, corrected 24 Dec 2026\n'+''.join('[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%s\n'%(a*1000,(a+d)*1000,x) for x,_,_,a,d in seg))
    subprocess.run(['ffmpeg','-v','error','-f','concat','-safe','0','-i',lst,'-i',meta,'-map','0:v','-map','0:a','-map_metadata','1','-map_chapters','1','-c','copy','-movflags','+faststart',dest],check=True)
    n=0; o=[]
    for x,f,s,a,d in seg:
        for u,v,w in F.parse_srt(P(s,'.srt')): n+=1; o.append('%d\n%s --> %s\n%s\n'%(n,F.srt_time(u+a),F.srt_time(v+a),w))
    io.open(P(NAME,'.srt'),'w',encoding='utf-8').write('\n'.join(o))
    got=float(F.probe(dest,'format=duration')[0]); fr=frames(dest); want=sum(frames(P(f)) for _,f,_,_,_ in seg); print('joined',F.hms(got),'drift %+.3f'%(got-t),'frames',fr,'of',want,'captions',n); assert fr==want and abs(got-t)<1
    print('\n'.join('%s %s'%('0:00' if not a else F.hms(a),x) for x,_,_,a,_ in seg)); return 0
if __name__=='__main__': sys.exit(main(sys.argv[1]))
