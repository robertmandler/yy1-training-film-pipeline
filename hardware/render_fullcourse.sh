#!/bin/sh
cd "C:/Users/willa/Hologram01/ESP-FLY/hardware" || exit 1
LOG=render_fullcourse.log
export COMIC_SCALE=1
export COMIC_CONCURRENCY=8
echo "START $(date '+%H:%M:%S')" > $LOG
for job in "sidetwo _v5" "missingpart _v2" "contents _v6"; do
  id=$(echo $job | cut -d' ' -f1)
  sfx=$(echo $job | cut -d' ' -f2)
  echo "=== $id$sfx BEGIN $(date '+%H:%M:%S') ===" >> $LOG
  python -u build_comic.py $id --suffix=$sfx >> $LOG 2>&1
  echo "=== $id$sfx EXIT $? at $(date '+%H:%M:%S') ===" >> $LOG
done
IDS=$(tr -d '\r' < comic_all_ids.txt | tr '\n' ' ')
python -u build_comic.py $IDS --no-render >> $LOG 2>&1
echo "RESTORE EXIT $? at $(date '+%H:%M:%S')" >> $LOG
echo "DONE $(date '+%H:%M:%S')" >> $LOG
