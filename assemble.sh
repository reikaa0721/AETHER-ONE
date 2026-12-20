#!/bin/bash
set -euo pipefail
mkdir -p public
clips=(0-12 12-18 18-22 22-26 26-29 29-32 32-39 39-42 42-50 50-56 56-62 62-64 64-68 68-70 70-76)
: > work/reel
for clip in "${clips[@]}"; do
  test -s "work/$clip.mp4"
  printf "file '%s.mp4'\n" "$clip" >> work/reel
done
ffmpeg -v error -y -f concat -safe 0 -i work/reel -i music/master.wav -i public/zh-Hans.vtt \
 -map 0:v -map 1:a -map 2:s -c:v copy -c:a aac -ar 48000 -b:a 256k -c:s mov_text \
 -metadata:s:s:0 language=zho -metadata:s:s:0 handler_name='简体中文' -disposition:s:0 0 \
 -metadata title='AETHER ONE — 2078' -metadata comment='A fictional future engineering concept film. Original score: Blue Meridian.' \
 -movflags +faststart public/AETHER-ONE.mp4
ffmpeg -v error -y -ss 14.42 -i public/AETHER-ONE.mp4 -frames:v 1 -q:v 2 public/poster.jpg
