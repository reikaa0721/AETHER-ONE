#!/bin/bash
set -euo pipefail
cat master/film.* > public/AETHER-ONE.mp4
sha256sum -c master/sha256
