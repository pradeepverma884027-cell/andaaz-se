#!/bin/bash
# Makes a 60s colour-changing test video (pale -> deep orange) with a tone track, for demo mode.
ffmpeg -y -v error -f lavfi -i "color=c=0xF4D3A0:s=1280x720:d=60,hue=h='t*0.6':s='1+t/30'" \
  -f lavfi -i "sine=frequency=220:duration=60" -vf "drawtext=text='Andaaz Se demo  %{pts\:hms}':fontcolor=white:fontsize=48:x=40:y=40" \
  -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest "$(dirname "$0")/demo.mp4" 2>/dev/null || \
ffmpeg -y -v error -f lavfi -i "testsrc=s=1280x720:d=60" -f lavfi -i "sine=frequency=220:duration=60" \
  -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest "$(dirname "$0")/demo.mp4"
echo "wrote sample/demo.mp4"
