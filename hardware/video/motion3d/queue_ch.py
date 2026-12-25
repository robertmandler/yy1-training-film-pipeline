# python queue_ch.py chNN STEP...   Renders one chapter, safe to run again (finished frames are kept).
# If Robert's local AI model (llama-server) is working, render on the built-in Intel chip and leave the NVIDIA card to him. If it is quiet, use the NVIDIA card, two workers.
# Never stops anything it did not start itself.
import sys,os,json,subprocess,time,psutil
from PIL import Image
B=r'C:\Program Files\Blender Foundation\Blender 5.0\blender.exe'; H=os.path.dirname(os.path.abspath(__file__)); ch=sys.argv[1]; steps=sys.argv[2:]; C=os.path.join(H,ch); os.makedirs(C+'/logs',exist_ok=True); N=60
def say(*a): print(time.strftime('%H:%M:%S'),*a,flush=True)
def cpu():
    t=0
    for p in psutil.process_iter(['name']):
        if (p.info['name'] or '').lower().startswith('llama-server'):
            try: c=p.cpu_times(); t+=c.user+c.system
            except psutil.Error: pass
    return t
def busy(s=6): a=cpu(); time.sleep(s); return (cpu()-a)/s>.35
def good(p):
    try: im=Image.open(p); im.load(); return im.size==(1920,1080) and os.path.getsize(p)>20000
    except Exception: return False
def run(a,log,intel): 
    e=dict(os.environ); x=[]
    if intel: e['VK_LOADER_DRIVERS_SELECT']='*igvk*'; x=['--gpu-backend','vulkan']
    return subprocess.Popen([B,'-b','--factory-startup',*x,'-P','scene.py','--',*map(str,a)],cwd=C,env=e,stdout=open(f'{C}/logs/{log}','w'),stderr=subprocess.STDOUT,creationflags=0x4000)
for s in steps: run([s,'track'],s+'.track.log',True).wait()
want={s:json.load(open(f'{C}/{s}.track.json'))['end'] for s in steps}
def fp(s,f): return f'{C}/frames/{s}/{f:04d}.jpg'
def blocks(): return [(s,a) for s in steps for a in range(0,want[s],N) if any(not os.path.exists(fp(s,f)) for f in range(a,min(a+N,want[s])))]
for s in steps:
    os.makedirs(f'{C}/frames/{s}',exist_ok=True)
    for f in range(want[s]):
        if os.path.exists(fp(s,f)) and not good(fp(s,f)): os.remove(fp(s,f)); say('redo',s,f)
mode=busy(); say(ch,'frames wanted',sum(want.values()),'| his model is','busy, using Intel chip' if mode else 'quiet, using NVIDIA card'); W=[]; tick=0; flip=0; tries={}
while True:
    W=[w for w in W if w[0].poll() is None]; todo=[b for b in blocks() if b not in [w[1] for w in W]]
    if not todo and not W: break
    while todo and len(W)<(1 if mode else 2):
        b=todo.pop(0); tries[b]=tries.get(b,0)+1
        if tries[b]>12: say('giving up on',b); sys.exit(1)
        W.append((run([b[0],'anim',b[1],b[1]+N],f'{b[0]}.{b[1]}.log',mode),b))
    now=busy(10); flip=flip+1 if now!=mode else 0
    if flip>=(2 if now else 4):                             # his model started: move off at once. Stopped: wait a little to be sure.
        mode=now; flip=0; say('his model is','busy, moving to the Intel chip' if mode else 'quiet, back to the NVIDIA card')
        for p,b in W: p.terminate(); p.wait(); tries[b]-=1
        W=[]
        for s in steps:                                     # a frame cut off half way is thrown out
            L=sorted((q for q in os.scandir(f'{C}/frames/{s}')),key=lambda q:-q.stat().st_mtime)[:4]
            for q in L:
                if not good(q.path): os.remove(q.path)
    tick+=1
    if tick%60==0: say('done',sum(len(os.listdir(f'{C}/frames/{s}')) for s in steps),'of',sum(want.values()))
bad=[(s,f) for s in steps for f in range(want[s]) if not good(fp(s,f))]
say('FINISHED',ch,{s:(want[s],len(os.listdir(f'{C}/frames/{s}'))) for s in steps},'bad frames',len(bad)); sys.exit(1 if bad else 0)
