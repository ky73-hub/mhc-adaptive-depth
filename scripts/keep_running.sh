#!/usr/bin/env bash
# Run one training job and restart it from its last checkpoint if it crashes (GPU out of memory,
# GPU reset, ...). Restarts use train.py --resume, which continues exactly from <out>/ckpt.pt;
# a run that already finished exits immediately.
#
#   bash scripts/keep_running.sh [--retries N] [--wait-pid PID] -- <train.py arguments, incl. --out>
#
# --wait-pid first waits for an already running job with the same --out to exit (e.g. one started
# without this wrapper), then resumes it if it did not finish.
# Stalls count as crashes: if <out>/log.jsonl has not changed for STALL_MIN minutes (default 15;
# a log line is written every log_every steps), the job is killed and resumed from its checkpoint.
# To stop a job for good, kill this wrapper first, then the python process: otherwise it restarts.
set -uo pipefail

RETRIES=5
WAIT_PID=
while [ $# -gt 0 ]; do
  case "$1" in
    --retries) RETRIES=$2; shift 2 ;;
    --wait-pid) WAIT_PID=$2; shift 2 ;;
    --) shift; break ;;
    *) echo "usage: $0 [--retries N] [--wait-pid PID] -- <train.py arguments>" >&2; exit 2 ;;
  esac
done

if [ -n "$WAIT_PID" ]; then
  while kill -0 "$WAIT_PID" 2>/dev/null; do sleep 30; done
fi

STALL_MIN=${STALL_MIN:-15}
OUT_DIR=
prev=
for a in "$@"; do [ "$prev" = "--out" ] && OUT_DIR=$a; prev=$a; done

# Run training once; kill it if its log stops changing for STALL_MIN minutes. Returns its exit code.
run_once() {
  python -m mhc_adaptive_depth.train --resume "$@" &
  local pid=$! started
  started=$(date +%s)
  while kill -0 "$pid" 2>/dev/null; do
    sleep 30
    local last=$started
    [ -n "$OUT_DIR" ] && [ -f "$OUT_DIR/log.jsonl" ] && last=$(stat -c %Y "$OUT_DIR/log.jsonl")
    [ "$last" -lt "$started" ] && last=$started
    if [ $(( $(date +%s) - last )) -gt $(( STALL_MIN * 60 )) ]; then
      echo "$(date '+%F %T') keep_running: no log progress for $STALL_MIN min; killing $pid" >&2
      kill "$pid"; sleep 10; kill -9 "$pid" 2>/dev/null
    fi
  done
  wait "$pid"
}

for i in $(seq 1 "$RETRIES"); do
  run_once "$@" && exit 0
  code=$?
  echo "$(date '+%F %T') keep_running: training exited with code $code; restart $i/$RETRIES in 60 s" >&2
  sleep 60
done
run_once "$@"
