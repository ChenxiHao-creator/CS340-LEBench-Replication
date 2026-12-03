#!/bin/bash
# setup_lebench.sh -- obtain and build the upstream LEBench benchmark at the pinned commit.
# All inputs (benchmark source) are fetched by this script; nothing upstream is committed here.
#
# Usage:
#   bash scripts/setup_lebench.sh
#
# Overridable environment variables:
#   LEBENCH_DIR    where to place the upstream repo   (default: ~/LEBench)
#   LEBENCH_COMMIT upstream commit to pin             (default: see original_commit.txt)
#   LEBENCH_REPO   upstream git URL                  (default: https://github.com/LinuxPerfStudy/LEBench.git)

set -euo pipefail

LEBENCH_REPO="${LEBENCH_REPO:-https://github.com/LinuxPerfStudy/LEBench.git}"
LEBENCH_COMMIT="${LEBENCH_COMMIT:-6aa7801a107d26e45eb65c7d827c7ea08059a3d3}"
LEBENCH_DIR="${LEBENCH_DIR:-$HOME/LEBench}"

echo "==> LEBench repo:   $LEBENCH_REPO"
echo "==> Pinned commit:  $LEBENCH_COMMIT"
echo "==> Install target: $LEBENCH_DIR"

if [ ! -d "$LEBENCH_DIR/.git" ]; then
    git clone "$LEBENCH_REPO" "$LEBENCH_DIR"
fi

cd "$LEBENCH_DIR"
git fetch --all --tags
git checkout "$LEBENCH_COMMIT"

# Build the benchmark binary exactly as upstream specifies (gcc -pthread -O0).
make -C TEST_DIR

echo "==> Done. OS_Eval built in $LEBENCH_DIR/TEST_DIR"
echo "==> Point the runners at it with: export LEBENCH_DIR=$LEBENCH_DIR"
