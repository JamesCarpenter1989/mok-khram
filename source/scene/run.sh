#!/bin/bash
# run.sh args -> shot.py under the lock with peak memory
exec 9>/tmp/render.lock; flock 9
python3 shot.py "$@" >/tmp/run.log 2>&1 9>&- & p=$!; P=0; while kill -0 $p 2>/dev/null; do m=$(awk '/VmHWM/{print $2}' /proc/$p/status 2>/dev/null); [ "${m:-0}" -gt $P ] && P=$m; sleep 1; done; wait $p; echo "exit $? peakMB $((P/1024))"; grep -E " Saved|rror:" /tmp/run.log
