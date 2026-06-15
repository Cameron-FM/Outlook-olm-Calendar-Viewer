#!/bin/bash
# Double-click to launch the calendar. Starts a local server and opens the browser.
cd "$(dirname "$0")"
PORT=8765
# Reuse server if already running, else start it.
if ! curl -s -o /dev/null "http://localhost:$PORT/index.html"; then
  python3 serve.py $PORT >/tmp/calserver.log 2>&1 &
  sleep 1
fi
open "http://localhost:$PORT/index.html"
echo "Calendar running at http://localhost:$PORT/index.html"
echo "Leave this window open while using the calendar. Close it to stop the server."
wait
