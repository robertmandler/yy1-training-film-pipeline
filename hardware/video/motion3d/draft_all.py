# draft_all.py OUT CH...   One small still near the end of every spoken sentence of every 3D step, from the scene itself (no labels). For looking before a long render: is the thing being said in the picture?
import json,os,re,subprocess,sys
B=r'C:\Program Files\Blender Foundation\Blender 5.0\blender.exe'; H=os.path.dirname(os.path.abspath(__file__)); O=sys.argv[1]
for ch in sys.argv[2:]:
    o=f'{O}/{ch}'; os.makedirs(o,exist_ok=True); note={}
    for q in json.load(open(f'{H}/{ch}/script.json',encoding='utf8')):
        if q.get('kind')=='photo' or not q['text']: continue
        i=q['id']; w=json.load(open(f'{H}/{ch}/{i}.words.json')); flat=[(t,d) for t,d,x in w for _ in re.findall(r"[\w']+",x)]; k=0; T=[]
        for a in re.findall(r'[^.?!]+[.?!]',q['text']):
            n=len(re.findall(r"[\w']+",a)); p=flat[min(k+n,len(flat))-1]; k+=n; t=round(p[0]+p[1]*.7,1); T.append(str(t)); note[f'{i}_{int(round(t*30))/30:05.1f}.jpg']=a.strip()
        e=dict(os.environ,OUT=o); r=subprocess.run([B,'-b','--factory-startup','-P','scene.py','--',i,'still',*T],cwd=f'{H}/{ch}',env=e,capture_output=True,text=True,errors='ignore',creationflags=0x4000)
        if 'Traceback' in r.stdout+r.stderr: print(ch,i,(r.stdout+r.stderr)[-400:])
    json.dump(note,open(o+'/say.json','w'),indent=1); print(ch,len(note),'sentences',len([f for f in os.listdir(o) if f.endswith('.jpg')]),'pictures',flush=True)
