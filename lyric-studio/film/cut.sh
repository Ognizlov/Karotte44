#!/bin/bash
# film/cut.sh <song> <from> <to> : joins work/<song>/film/*.png with the sound (seconds of the song) -> out/<song>-3d.mp4
set -e; cd "$(dirname "$0")/.."; a=$(ls songs/$1/audio.*); len=$(echo "$3 - $2" | bc)
ffmpeg -v error -y -framerate 30 -i work/$1/film/%05d.png -ss $2 -i $a -t $len \
  -vf "scale=1080:1920:flags=lanczos:out_color_matrix=bt709:out_range=tv,unsharp=5:5:0.45:5:5:0,format=yuv420p" -af "afade=in:d=0.008,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000" \
  -c:v libx264 -preset slow -crf 15 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart out/$1-3d.mp4
