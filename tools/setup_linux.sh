#!/usr/bin/env bash
# One-time setup on Ubuntu 24.04 (also works on 22.04).
# Creates a virtual environment in .venv and installs requirements.txt.
#
# Usage (from anywhere):
#   ./tools/setup_linux.sh
# Then run scripts with:
#   .venv/bin/python <script.py>      or      source .venv/bin/activate
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PY="${PYTHON:-/usr/bin/python3}"

echo "[INFO] Repo: $ROOT"
echo "[INFO] Python: $($PY --version 2>&1) ($PY)"

# Ubuntu 24.04 blocks 'pip install' into the system Python (PEP 668), so we always use a venv.
if ! "$PY" -c "import venv, ensurepip" >/dev/null 2>&1; then
  echo "[INFO] python3-venv is missing. Installing (needs sudo)..."
  sudo apt-get update && sudo apt-get install -y python3-venv python3-pip
fi

if [ ! -x .venv/bin/python ]; then
  "$PY" -m venv .venv
  echo "[INFO] Created .venv"
fi
.venv/bin/python -m pip install --upgrade pip -q
.venv/bin/python -m pip install -r requirements.txt -q
echo "[OK] Done. Try:"
echo "     .venv/bin/python 02_Robotics-Core/Perception/scripts/render_vision_sensors.py"
