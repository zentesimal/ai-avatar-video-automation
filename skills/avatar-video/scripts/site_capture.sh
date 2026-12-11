#!/bin/bash
# Real screenshot of a web page for B-roll (site_scroll, post_cite), with headless Chrome.
#   site_capture.sh URL OUT.jpg [WINDOW_HEIGHT=5200] [KEEP_HEIGHT]
# A tall window loads lazy images; KEEP_HEIGHT crops from the TOP (default WINDOW_HEIGHT - 460) so the
# cookie banner, which sticks to the bottom of the window, is left out. Use WINDOW_HEIGHT=1100 and
# KEEP_HEIGHT=790 for one post's header and cover.
# Needs the network outside the sandbox. Never use `sips -c` to crop: it crops from the centre.
set -e
url="$1"; out="$2"; h="${3:-5200}"; keep="${4:-$((h - 460))}"
tmp=$(mktemp -d)
# Chrome: $CHROME_PATH, else the usual macOS, Linux and Windows (Git Bash) locations
chrome="${CHROME_PATH:-}"
for c in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" google-chrome google-chrome-stable chromium chromium-browser \
         "/c/Program Files/Google/Chrome/Application/chrome.exe"; do
  [ -n "$chrome" ] && break
  if [ -x "$c" ] || command -v "$c" >/dev/null 2>&1; then chrome="$c"; fi
done
[ -n "$chrome" ] || { echo "site_capture: Chrome not found; install it or set CHROME_PATH" >&2; exit 1; }
"$chrome" --headless=new --disable-gpu --hide-scrollbars \
  --window-size=1440,"$h" --virtual-time-budget=15000 --screenshot="$tmp/full.png" "$url" >/dev/null 2>&1
ffmpeg -v error -y -i "$tmp/full.png" -vf "crop=1440:$keep:0:0" -q:v 3 "$out"
rm -rf "$tmp"
echo "$out (1440x$keep)"
