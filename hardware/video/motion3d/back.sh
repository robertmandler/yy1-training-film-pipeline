export VK_LOADER_DRIVERS_SELECT='*ig*vk*' POOL=256; B="/c/Program Files/Blender Foundation/Blender 5.0/blender.exe"
for s in 725 685; do "$B" -b --factory-startup --gpu-backend vulkan -P touch_scene_lowmem.py -- anim $s $((s+40)) > b_$s.log 2>&1; done
