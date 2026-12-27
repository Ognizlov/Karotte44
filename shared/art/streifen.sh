#!/bin/bash
# Macht aus jedem Hintergrund den schmalen Streifen für Spielerzeilen (sparsam: 7-mal weniger Bildpunkte als das große Bild).
#   bash streifen.sh ORDNER   liest ORDNER/bg/<id>.avif, schreibt ORDNER/bg/<id>-z.avif. Danach upload.py ORDNER
cd "$1/bg" || exit 1
ls | grep -E '^[a-z0-9-]+\.avif$' | grep -vE -- '-(m|z)\.avif$' | sed 's/\.avif$//' | SVT_LOG=1 xargs -P 2 -I{} ffmpeg -y -loglevel error -i {}.avif -map 0:v:0 -vf 'crop=iw:iw/3,scale=480:160:flags=lanczos' \
  -c:v libsvtav1 -crf 36 -preset 5 -pix_fmt yuv420p10le -svtav1-params keyint=-1:tune=0 -loop 0 -f avif {}-z.avif
