#!/bin/bash
# Bina video penuh:  ./build.sh   (perlu python3 + numpy opencv scipy pillow, node + playwright, ffmpeg)
set -e; cd "$(dirname "$0")"; PY=${PY:-python3}; export BUILD=${BUILD:-$PWD/../build}; mkdir -p "$BUILD" ../out
$PY render.py assets; $PY music.py "$BUILD/music.wav"
N=$($PY -c "import render;print(int(render.DUR*render.FPS))"); J=${J:-$(nproc)}; : > "$BUILD/list.txt"
for ((i=0;i<J;i++)); do $PY render.py frames $((N*i/J)) $((N*(i+1)/J)) "$BUILD/p$i.mp4" & pids+=($!); echo "file 'p$i.mp4'" >> "$BUILD/list.txt"; done
for p in "${pids[@]}"; do wait "$p" || { echo "render gagal" >&2; exit 1; }; done
ffmpeg -v error -y -f concat -safe 0 -i "$BUILD/list.txt" -i "$BUILD/music.wav" -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -af loudnorm=I=-14:TP=-1.5 -ar 44100 -shortest -movflags +faststart ../out/gtr35-malam-kl.mp4
