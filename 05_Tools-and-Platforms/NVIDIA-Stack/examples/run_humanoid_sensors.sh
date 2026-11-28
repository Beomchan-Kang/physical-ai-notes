#!/usr/bin/env bash
# Run humanoid_sensors.py with Isaac Lab 3.0 on Ubuntu 24.04.
#
# Usage:
#   ./run_humanoid_sensors.sh                 # GUI (kit viewer)
#   ./run_humanoid_sensors.sh --headless      # no window (e.g. over SSH)
#   ./run_humanoid_sensors.sh --save_images   # also save head camera images to ./outputs
#
# Environment variables:
#   ISAACLAB_DIR   Isaac Lab checkout (default: ~/IsaacLab)
set -euo pipefail

ISAACLAB_DIR="${ISAACLAB_DIR:-$HOME/IsaacLab}"
SCRIPT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/humanoid_sensors.py"

if ! command -v uv >/dev/null 2>&1; then
  echo "[ERROR] uv not found. Install it first:"
  echo "        curl -LsSf https://astral.sh/uv/install.sh | sh && source ~/.bashrc"
  exit 1
fi
if [ ! -d "$ISAACLAB_DIR" ]; then
  echo "[ERROR] Isaac Lab not found at $ISAACLAB_DIR"
  echo "        git clone -b release/3.0.0 https://github.com/isaac-sim/IsaacLab.git ~/IsaacLab"
  echo "        (or set ISAACLAB_DIR=/your/path)"
  exit 1
fi
if ! command -v nvidia-smi >/dev/null 2>&1; then
  echo "[WARN] nvidia-smi not found. An NVIDIA driver (>= 580.65.06 for Isaac Lab 3.0) is required."
fi

VIZ_ARGS=(--viz kit)
for a in "$@"; do
  if [ "$a" = "--headless" ]; then VIZ_ARGS=(); fi
done
ARGS=()
for a in "$@"; do
  [ "$a" = "--headless" ] || ARGS+=("$a")
done

cd "$ISAACLAB_DIR"
echo "[INFO] Isaac Lab: $ISAACLAB_DIR ($(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo '?'))"
echo "[INFO] Running: uv run --extra isaacsim python $SCRIPT ${VIZ_ARGS[*]} ${ARGS[*]:-}"
uv run --extra isaacsim python "$SCRIPT" "${VIZ_ARGS[@]}" "${ARGS[@]}"
