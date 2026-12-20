#!/bin/sh
# Build the interactive cabin's equirectangular maps from licensed film textures.
set -eu
for map in daymap clouds nightmap; do
  ffmpeg -v error -y -i "assets/8k_earth_$map.jpg" -vf 'scale=2048:1024:flags=lanczos' -c:v libwebp -quality 83 "public/art/$map.webp"
done
