# still.sh CHxx OUT STEP T T T [-- STEP T ...]   quick pictures at given seconds
export VK_LOADER_DRIVERS_SELECT="*igvk*"   # test pictures use the built-in Intel chip, so they do not slow the real render
B="/c/Program Files/Blender Foundation/Blender 5.0/blender.exe"; c=$1; export OUT=$2; shift 2; mkdir -p "$OUT"; cd "$(dirname "$0")/$c"
while [ $# -gt 0 ]; do s=$1; shift; t=(); while [ $# -gt 0 ] && [ "$1" != "--" ]; do t+=("$1"); shift; done; shift; "$B" -b --factory-startup --gpu-backend vulkan -P scene.py -- $s still "${t[@]}" 2>&1 | grep -E "Error|Traceback|File|line [0-9]|not spoken|buffer full" | sort | uniq -c | head -8; done
