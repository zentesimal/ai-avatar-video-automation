#!/bin/bash
# Check an avatar camera file before mounting it: format, sync with the voice and a contact sheet.
#   check_cam.sh CAM.mp4 [OUT_DIR]
# Prints resolution, fps, duration, when speech starts (must match the other camera and the voice,
# e.g. 0.358 s) and the long pauses (must fall at the same times in A and B). Writes OUT_DIR/<name>-sheet.jpg
# with 6 frames spread over the video: look for the face direction (B never turns to camera),
# expressiveness, hands in frame and the hoodie/logo matching the other camera.
set -e
f="$1"; out="${2:-$(dirname "$f")}"; name=$(basename "${f%.*}")
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate -show_entries format=duration -of compact "$f"
echo -n "speech starts: "; ffmpeg -v info -i "$f" -t 3 -vn -af silencedetect=n=-35dB:d=0.2 -f null - 2>&1 | grep -o "silence_end: [0-9.]*" | head -1
echo "long pauses (>1 s):"; ffmpeg -v info -i "$f" -vn -af silencedetect=n=-35dB:d=1.0 -f null - 2>&1 | grep -o "silence_start: [0-9.]*"
n=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$f")
sel=$(python3 -c "n=$n; print('+'.join(f'eq(n\\\\,{int(n*k/7)})' for k in range(1,7)))")
ffmpeg -v error -y -i "$f" -vf "select='$sel',scale=640:-1,tile=3x2" -frames:v 1 -vsync 0 "$out/$name-sheet.jpg"
echo "sheet: $out/$name-sheet.jpg"
