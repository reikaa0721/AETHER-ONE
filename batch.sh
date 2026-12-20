#!/bin/bash
set -e
for t in "$@"; do 
  python film.py ${t%-*} ${t#*-} 1920 60 work/$t.mp4 > work/$t.log
done
