#!/bin/bash
# Synthesize the two homemade effects into DIR (template/assets/sfx already has them):
#   chime.wav  bright short bell ("clin") for chapter cards and the phone notification. Not a whoosh:
#              the user found the whoosh sounded like wind.
#   key.wav    soft key click for typed text (one every other character).
#   make_sfx.sh DIR
set -e
d="${1:-.}"
ffmpeg -v error -y -f lavfi -i "aevalsrc='0.55*sin(2*PI*1568*t)*exp(-5*t)+0.3*sin(2*PI*3136*t)*exp(-8*t)+0.14*sin(2*PI*4704*t+0.5)*exp(-12*t)+0.08*sin(2*PI*6272*t)*exp(-16*t)':s=48000:d=1.4" \
  -af "afade=t=in:d=0.004,volume=0.9" "$d/chime.wav"
ffmpeg -v error -y -f lavfi -i "anoisesrc=d=0.035:c=pink:a=0.6" -af "highpass=f=1800,lowpass=f=7000,afade=t=out:st=0.005:d=0.03" -ar 48000 "$d/key.wav"
echo "$d/chime.wav $d/key.wav"
