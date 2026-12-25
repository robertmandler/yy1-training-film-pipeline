# Finish one chapter: labels and voice on every step, join, check, phone copy, first and last picture of each step.
# python final_ch.py ch02 ch02_settings_and_buttons_v1.mp4 PICTURE_FOLDER
import json,os,re,subprocess,sys
c,F,O=sys.argv[1:4]; ids=[q['id'] for q in json.load(open(f'{c}/script.json',encoding='utf8'))]; os.makedirs(O,exist_ok=True)
run=lambda *a:subprocess.run(a,capture_output=True,text=True,encoding='utf8',errors='replace')
m=run(sys.executable,'finish_ch.py',c,'make',*ids); D={l.split()[0]:float(l.split()[1]) for l in m.stdout.splitlines() if len(l.split())==2 and l.split()[0] in ids}
if list(D)!=ids: raise SystemExit(f'steps made {list(D)} of {ids}\n{m.stderr[-900:]}')
j=run(sys.executable,'finish_ch.py',c,'join',F); assert os.path.exists(F),j.stderr[-900:]
pr=json.loads(run('ffprobe','-v','error','-show_entries','stream=codec_type,duration,width,height','-of','json',F).stdout)['streams']; T=sum(D.values()); bad=[]
for s in pr:
    if abs(float(s['duration'])-T)>.15: bad.append(f"{s['codec_type']} lasts {s['duration']}, steps add to {T:.2f}")
def black(*src): return run('ffmpeg','-hide_banner',*src,'-vf','blackdetect=d=0.1:pix_th=0.05','-an','-f','null','-').stderr.count('black_start')
def quiet(*src): return len(re.findall('silence_start',run('ffmpeg','-hide_banner',*src,'-af','silencedetect=n=-45dB:d=3','-vn','-f','null','-').stderr))
b=black('-i',F); q=quiet('-i',F); l=re.search(r'Input Integrated:\s*(-?[\d.]+)',run('ffmpeg','-hide_banner','-i',F,'-af','loudnorm=print_format=summary','-vn','-f','null','-').stderr); l=float(l[1])
kb=black('-f','lavfi','-i','color=black:s=320x180:d=1'); kq=quiet('-f','lavfi','-i','anullsrc=d=5')
if b: bad.append(f'{b} black stretches')
if q: bad.append(f'{q} silent stretches over 3 s')
if not -17.5<l<-14.5: bad.append(f'loudness {l}')
if not(kb and kq): bad.append('the black or silence test itself does not work')
t=0
for i in ids:
    for k,x in (('a',t+.35),('b',t+D[i]-.35)): run('ffmpeg','-y','-ss',f'{x:.2f}','-i',F,'-frames:v','1','-vf','scale=768:-1',f'{O}/{ids.index(i)+1:02d}{k}_{x:06.2f}.jpg')
    t+=D[i]
P=F.replace('.mp4','_phone.mp4'); run('ffmpeg','-y','-v','error','-i',F,'-c:v','libx264','-preset','slow','-crf','24','-vf','scale=1280:-2','-c:a','aac','-b:a','128k','-movflags','+faststart',P); mb=os.path.getsize(P)/2**20
if mb>29: bad.append(f'phone copy {mb:.1f} MB')
print(f'{F}: {len(ids)} steps, {T:.1f} s, loudness {l} LUFS, phone copy {mb:.1f} MB | wrong controls caught: black {kb}, silence {kq} | faults {len(bad)}',*bad,sep='\n  ')
