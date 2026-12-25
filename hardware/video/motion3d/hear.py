# Listen to a finished film and compare the words with the chapter's script.   python hear.py chNN FILM.mp4
# Wrong control: the same words are compared with another chapter's script and must score low.
import sys,json,re,difflib,subprocess
import numpy as np
from faster_whisper import WhisperModel
CH,FILM=sys.argv[1:3]; other='ch04' if CH!='ch04' else 'ch05'
ONES='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(); TENS='x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
def say(n):
    n=int(n)
    if n<20: return ONES[n]
    if n<100: return TENS[n//10]+(' '+ONES[n%10] if n%10 else '')
    if n<1000: return ONES[n//100]+' hundred'+(' and '+say(n%100) if n%100 else '')
    return ' '.join(ONES[int(c)] for c in str(n))
def words(t):
    t=t.lower().replace('°',' degrees ').replace('%',' percent '); t=re.sub(r'(\d)\.(\d)',r'\1 point \2',t); t=re.sub(r'\d+',lambda m:' '+say(m[0])+' ',t); t=re.sub(r"[^a-z' ]",' ',t)
    return t.replace("'",'').split()
S=lambda c:[(q['id'],words(q['text'] or q.get('said',''))) for q in json.load(open(f'{c}/script.json',encoding='utf8'))]
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4); seg,_=m.transcribe(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',FILM,'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32),beam_size=5,condition_on_previous_text=False); heard=words(' '.join(x.text for x in seg))
def score(sc):
    w=[x for _,t in sc for x in t]; o=difflib.SequenceMatcher(None,w,heard,False); return sum(b.size for b in o.get_matching_blocks())/max(1,len(w)),o,w
a,o,w=score(S(CH)); b,_,_=score(S(other)); at=[i for i,t in S(CH) for _ in t]
lost=extra=0; F=[]
for tag,i,j,k,l in o.get_opcodes():
    if tag=='equal' or ''.join(w[i:j])==''.join(heard[k:l]): continue
    lost+=j-i; extra+=l-k
    if j-i>=4 or l-k>=4: F.append((i,j,k,l))          # four or more words in a row missing, or spoken but in no script
print(f'{FILM}: script words {len(w)}, heard {len(heard)}, match {a:.1%} | wrong script ({other}) {b:.1%} | words lost {lost}, spoken but not in the script {extra} | FAULTS {len(F)}')
for tag,i,j,k,l in o.get_opcodes():
    if tag!='equal' and ''.join(w[i:j])!=''.join(heard[k:l]): print('   ',at[min(i,len(at)-1)],'| script:',' '.join(w[i:j]) or '-','| heard:',' '.join(heard[k:l]) or '-')
