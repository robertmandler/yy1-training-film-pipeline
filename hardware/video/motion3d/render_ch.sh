# render_ch.sh chNN STEP...   two workers, 150-frame blocks, skips finished frames, reports counts and errors
B="/c/Program Files/Blender Foundation/Blender 5.0/blender.exe"; cd "$(dirname "$0")/$1"; shift; mkdir -p logs
for s in "$@"; do "$B" -b --factory-startup -P scene.py -- $s track > logs/$s.track.log 2>&1; done
n(){ python -c "import json;print(json.load(open('$1.track.json'))['end'])"; }
: > blocks.txt; for s in "$@"; do e=$(n $s); for ((a=0;a<e;a+=150)); do echo "$s $a $((a+150))" >> blocks.txt; done; done
w(){ awk -v k=$1 'NR%2==k' blocks.txt | while read s a b; do "$B" -b --factory-startup -P scene.py -- $s anim $a $b > logs/$s.$a.log 2>&1 < /dev/null; done; }
date; w 0 & w 1 & wait; date
for s in "$@"; do echo "$s want $(n $s) have $(ls frames/$s | wc -l) tiny $(find frames/$s -name '*.jpg' -size -20k | wc -l)"; done
echo "shadow errors $(cat logs/*.log | grep -c 'buffer full')  other errors $(cat logs/*.log | grep -cE 'Error|Traceback')"
