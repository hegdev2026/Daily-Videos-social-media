#!/bin/bash
# After animate.py: smooth the clips, assemble the video, export stems.  Usage: studio/finish.sh specs/01.json
set -euo pipefail
cd "$(dirname "$0")/.."
spec=$1
n=$(basename "$spec" .json)
S=$HOME/new-rhymes-studio
read -r title take < <(python3 -c 'import json,sys;d=json.load(open(sys.argv[1]));print(d["title"].replace(" ","_"),d["music"]["take"])' "$spec")
title=${title//_/ }
quiet="nice -n 10 taskset -c 16-23"
$quiet $S/venv/bin/python -u studio/smooth.py "$spec"
$quiet $S/venv/bin/python -u studio/assemble.py "$spec" "$S/work/$n/music/$take"
ffmpeg -y -loglevel error -i "$S/work/$n/music/stems/htdemucs/${take%.wav}/no_vocals.wav" -c:a aac -b:a 192k "audio/${title}_instrumental.m4a"
ffmpeg -y -loglevel error -i "$S/work/$n/audio/sfx.wav" -c:a aac -b:a 192k "audio/${title}_sfx.m4a"
echo DONE
