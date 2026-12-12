#!/bin/bash
# Screenshot one page (or one block of it) from a scratch copy of the guide.
#
#   FG_SCRATCH=/some/scratch/folder _tools/shot.sh <tag> "<page>?<query>" <out.png> [width] [height] [light]
#
#   query   comma-separated: all | <seg data-v or element id to click> | only=<css selector>
#           example: "m3/2-pointpillars.html?all,only=.demo"   (use %23 for # in a selector)
#   width   default 760. Under 500 the page is shown in a narrow frame (a true phone-width layout).
#   light   pass the word light as the last argument for the light theme (default is dark).
#
# Do not scroll to a block to capture it: headless Chrome returns a blank image. Use only=.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(dirname "$HERE")"
: "${FG_SCRATCH:?set FG_SCRATCH to a scratch folder}"
CHROME="${CHROME:-/mnt/c/Program Files/Google/Chrome/Application/chrome.exe}"
[ $# -ge 3 ] || { echo 'usage: shot.sh <tag> "<page>?<query>" <out.png> [width] [height] [light]'; exit 2; }
TAG="$1"; URL="$2"; OUT="$3"; W="${4:-760}"; H="${5:-900}"; THEME="${6:-dark}"
T="$FG_SCRATCH/fgshot-$TAG"; rm -rf "$T"; mkdir -p "$T"; cp -r "$ROOT"/. "$T"/
f="${URL%%\?*}"; q=""; [[ "$URL" == *\?* ]] && q="?${URL#*\?}"
up="$(dirname "$f" | sed 's#[^/.][^/]*#..#g')"; [ "$up" = "." ] && up="" || up="$up/"
sed -i "s#</body>#<script src=\"${up}_tools/shot.js\" defer></script></body>#" "$T/$f"
[ "$THEME" = "light" ] && sed -i 's/prefers-color-scheme: dark/prefers-color-scheme: nomatch/' "$T/assets/style.css"
mkdir -p "$(dirname "$OUT")"
if [ "$W" -lt 500 ]; then
  enc="$(python3 -I -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1],safe=""))' "$f$q")"
  TARGET="file:$(wslpath -m "$T/_tools/frame.html")?w=$W&h=$H&src=../$enc"; WIN="760,$H"
else
  TARGET="file:$(wslpath -m "$T/$f")$q"; WIN="$W,$H"
fi
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size="$WIN" --virtual-time-budget=4000 --screenshot="$(wslpath -w "$OUT")" "$TARGET" >/dev/null 2>&1
rm -rf "$T"
[ -s "$OUT" ] && echo "saved $OUT" || { echo "no screenshot produced"; exit 1; }
