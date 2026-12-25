#!/bin/sh
cd "C:/Users/willa/Hologram01/ESP-FLY/hardware" || exit 1
LOG=render_contents_v5.log
echo "START $(date '+%H:%M:%S')" > $LOG
export COMIC_SCALE=1
export COMIC_CONCURRENCY=8
python -u build_comic.py contents --suffix=_v5 >> $LOG 2>&1
echo "RENDER EXIT $? at $(date '+%H:%M:%S')" >> $LOG
python -u build_comic.py $(tr '\n' ' ' < comic_all_ids.txt) --no-render >> $LOG 2>&1
echo "RESTORE EXIT $? at $(date '+%H:%M:%S')" >> $LOG
echo "DONE $(date '+%H:%M:%S')" >> $LOG
