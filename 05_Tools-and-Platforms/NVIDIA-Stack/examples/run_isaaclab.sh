#!/usr/bin/env bash
# Generic launcher: run any example in this folder with Isaac Lab 3.0 on Ubuntu 24.04.
#
# Usage:
#   ./run_isaaclab.sh <script.py> [--headless] [script args...]
# Examples:
#   ./run_isaaclab.sh humanoid_sensors.py --save_images
#   ./run_isaaclab.sh pd_gain_sweep.py --headless
#   ./run_isaaclab.sh amr_sensors.py
#
# Environment variables:
#   ISAACLAB_DIR   Isaac Lab checkout (default: ~/IsaacLab, branch release/3.0.0)
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ISAACLAB_DIR="${ISAACLAB_DIR:-$HOME/IsaacLab}"

if [ $# -lt 1 ]; then
  echo "Usage: $0 <script.py> [--headless] [args...]"; ls "$HERE"/*.py | xargs -n1 basename; exit 1
fi
SCRIPT="$1"; shift
[ -f "$SCRIPT" ] || SCRIPT="$HERE/$SCRIPT"
[ -f "$SCRIPT" ] || { echo "[ERROR] script not found: $SCRIPT"; exit 1; }
SCRIPT="$(cd "$(dirname "$SCRIPT")" && pwd)/$(basename "$SCRIPT")"

command -v uv >/dev/null 2>&1 || {
  echo "[ERROR] uv not found: curl -LsSf https://astral.sh/uv/install.sh | sh && source ~/.bashrc"; exit 1; }
[ -d "$ISAACLAB_DIR" ] || {
  echo "[ERROR] Isaac Lab not found at $ISAACLAB_DIR"
  echo "        git clone -b release/3.0.0 https://github.com/isaac-sim/IsaacLab.git ~/IsaacLab"; exit 1; }
command -v nvidia-smi >/dev/null 2>&1 || echo "[WARN] nvidia-smi not found (driver >= 580.65.06 required)."

VIZ=(--viz kit)
ARGS=()
for a in "$@"; do
  if [ "$a" = "--headless" ]; then VIZ=(); else ARGS+=("$a"); fi
done

# outputs (csv/png) are written relative to the current directory -> keep them next to the examples
OUTDIR="$HERE/outputs"; mkdir -p "$OUTDIR"
cd "$ISAACLAB_DIR"
echo "[INFO] Isaac Lab: $ISAACLAB_DIR ($(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo '?'))"
echo "[INFO] uv run --extra isaacsim python $SCRIPT ${VIZ[*]} ${ARGS[*]:-}"
EXAMPLES_OUTDIR="$OUTDIR" uv run --extra isaacsim python "$SCRIPT" "${VIZ[@]}" "${ARGS[@]}"
