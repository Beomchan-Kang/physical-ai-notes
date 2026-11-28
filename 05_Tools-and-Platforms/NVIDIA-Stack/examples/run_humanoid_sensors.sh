#!/usr/bin/env bash
# Shortcut for: ./run_isaaclab.sh humanoid_sensors.py [args]
exec "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/run_isaaclab.sh" humanoid_sensors.py "$@"
