# draft_labels.py chNN OUT [STEP ...]   BEFORE a long render: labels, pointers and captions drawn on small draft stills.
# Looks at the end of every sentence and the middle of every pointer label. Needs STEP.track.json (scene.py -- STEP track). Uses the Intel chip, so a render on the NVIDIA card can go on.
import sys,os,re,subprocess,glob
CH,OUT,only=sys.argv[1],sys.argv[2],sys.argv[3:]; src=open('finish_ch.py',encoding='utf8').read(); sys.argv=['x',CH,'none']; exec(compile(src.split("if __name__=='__main__':")[0],'finish_ch.py','exec'),globals())
BL=r'C:\Program Files\Blender Foundation\Blender 5.0\blender.exe'; H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.abspath(OUT); os.makedirs(OUT+'/raw',exist_ok=True); done=[]
for i in SC:
    if (only and i not in only) or not os.path.exists(f'{CH}/{i}.track.json'): continue
    s=Step(i); ts={round(c[1]-.6 if c[1]<1e8 else s.dur-1.2,1) for c in s.cap}|{round((a+min(b,s.dur))/2,1) for a,b,*_ in s.lab.get('ptr',[])}; ts=sorted(t for t in ts if not any(g[0]<=t<g[1] for g in s.lab.get('full',[])))
    keep=[]
    for t in ts:
        if not keep or t-keep[-1]>.6: keep.append(t)
    e=dict(os.environ,OUT=OUT+'/raw',VK_LOADER_DRIVERS_SELECT='*igvk*'); r=subprocess.run([BL,'-b','--factory-startup','--gpu-backend','vulkan','-P','scene.py','--',i,'still',*map(str,keep)],cwd=f'{H}/{CH}',env=e,capture_output=True,text=True,errors='ignore',creationflags=0x4000)
    if 'Traceback' in r.stdout+r.stderr: print(CH,i,(r.stdout+r.stderr)[-300:])
    for t in keep:
        f=int(round(t*30)); p=f'{OUT}/raw/{i}_{f/30:05.1f}.jpg'
        if not os.path.exists(p): print('no still',p); continue
        im=Image.open(p).convert('RGB').resize((1920,1080)).convert('RGBA'); im=caption(title(Image.alpha_composite(im,overlay(s,f)),s,f/30),s,f/30).convert('RGB').resize((640,360)); ImageDraw.Draw(im).text((4,346),f'{i} {t}',fill='white',stroke_width=1,stroke_fill='black'); done.append(im)
for k in range(0,len(done),18):
    S=Image.new('RGB',(1920,360*((len(done[k:k+18])+2)//3)))
    for n,im in enumerate(done[k:k+18]): S.paste(im,((n%3)*640,(n//3)*360))
    S.save(f'{OUT}/labels{k//18+1}.png')
print(CH,len(done),'pictures')
