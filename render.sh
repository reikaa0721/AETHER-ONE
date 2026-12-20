#!/bin/bash
set -euo pipefail
mkdir -p work
python music/score.py
bash batch.sh 0-12 12-18 18-22 22-26 26-29 29-32 32-39 39-42 42-50 50-56 56-62 62-64 64-68 68-70 70-76
bash assemble.sh
