#!/bin/zsh
# v3: window tracked by id; recording aborts if the demo doesn't start. Top strip is cropped in post.
OUT=/tmp/dol_live.mov; rm -f $OUT /tmp/dol_marks.txt
mark(){ echo "$1 $(( $(date +%s) - T0 ))" >> /tmp/dol_marks.txt; }
WID=$(osascript <<'OSA'
tell application "Terminal"
  activate
  set t to do script "clear"
  delay 0.8
  set w to (first window whose selected tab is t)
  set bounds of w to {0, 25, 1512, 982}
  set font size of current settings of t to 24
  set index of w to 1
  return id of w
end tell
OSA
)
echo "terminal window id: $WID"
sleep 1.2
screencapture -v -V 75 -x -k $OUT &
REC=$!
T0=$(date +%s); mark start
osascript -e "tell application \"Terminal\" to do script \"clear; ~/projects/day-one-lab/docs/video/live-demo.sh\" in window id $WID"
started=0; for i in {1..20}; do pgrep -f "docs/video/live-demo.sh" >/dev/null && { started=1; break; }; sleep 0.2; done
if [ $started = 0 ]; then kill -INT $REC 2>/dev/null; sleep 1; rm -f $OUT; echo "ABORTED: demo did not start, recording deleted"; exit 1; fi
while pgrep -f "docs/video/live-demo.sh" >/dev/null; do sleep 0.3; done; mark site
osascript <<'OSA'
tell application "Safari"
  activate
  make new document with properties {URL:"https://day-one-lab.amplify.app/"}
  delay 0.3
  set bounds of front window to {0, 25, 1512, 982}
end tell
OSA
sleep 11; mark repo
osascript -e 'tell application "Safari" to set URL of front document to "https://github.com/Suju75/day-one-lab#architecture"'
sleep 12; mark end
kill -INT $REC 2>/dev/null; wait
osascript -e 'tell application "Safari" to close front window' -e "tell application \"Terminal\" to close window id $WID" >/dev/null 2>&1
ls -la $OUT | awk '{print $5}'; cat /tmp/dol_marks.txt
