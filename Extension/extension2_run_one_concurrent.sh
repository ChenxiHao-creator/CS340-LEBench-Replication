#!/bin/bash
# Usage: ./run_one_concurrent.sh <TAG> <COPY> <CORE>
# Example: ./run_one_concurrent.sh stateB_shared_run1 i1 0
TAG=$1; COPY=$2; CORE=$3
# All paths are overridable via environment variables; no hard-coded absolute paths.
WORKSPACE_DIR="${WORKSPACE_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
LOG_DIR="${LOG_DIR:-$WORKSPACE_DIR/logs/$(whoami)}"
LEBENCH_DIR="${LEBENCH_DIR:-$HOME/LEBench_${COPY}}"
KVERSION="${KVERSION:-$(uname -r)}"
mkdir -p "$LOG_DIR"
LOG_FILE="$LOG_DIR/${TAG}_inst${COPY}.log"
PERF_FILE="$LOG_DIR/${TAG}_inst${COPY}_perf_stat.txt"

PERF_BIN=$(command -v perf || ls /usr/lib/linux-tools/*/perf 2>/dev/null | head -n 1)
echo "[perf] using: $PERF_BIN" >> $LOG_FILE

cd "$LEBENCH_DIR" && echo "$KVERSION" > kern_list
rm -f "$LEBENCH_DIR"/output.*.csv "$LEBENCH_DIR"/output_file.csv

cd "$LEBENCH_DIR/TEST_DIR"
sudo $PERF_BIN stat -o "$PERF_FILE" \
  -e task-clock,cycles,instructions,context-switches,page-faults,cpu/event=0xcb,umask=0x01/ \
  -- env LEBENCH_DIR="$LEBENCH_DIR" taskset -c $CORE ./OS_Eval 0 "$KVERSION" >> $LOG_FILE 2>&1

LATEST_CSV=$(ls -t "$LEBENCH_DIR"/output.*.csv 2>/dev/null | head -n 1)
[ -n "$LATEST_CSV" ] && mv "$LATEST_CSV" "$LOG_DIR/${TAG}_inst${COPY}_data.csv"

# Append the perf stat report to the end of the .log file
# (consistent with the existing convention)
if [ -s "$PERF_FILE" ]; then
    { echo ""; echo "########## perf stat report ##########"; cat "$PERF_FILE"; } >> "$LOG_FILE"
fi
echo "done: $TAG inst$COPY" >> $LOG_FILE
