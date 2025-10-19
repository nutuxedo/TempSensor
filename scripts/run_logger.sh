#!/usr/bin/env bash
# Simple launcher for the TempSensor serial logger (workspace venv)
# Usage examples:
#  ./scripts/run_logger.sh live    -> runs logger with live plot (replace /dev/ttyACM0 if needed)
#  ./scripts/run_logger.sh sim 10  -> runs simulate for 10 seconds

set -euo pipefail
cmd=${1:-live}
# port may be empty — we'll auto-detect if not provided
port=${2:-}
out=${3:-data.csv}

if [[ "$cmd" == "live" ]]; then
  # If no port was provided try to auto-detect common serial device paths
  if [[ -z "$port" ]]; then
    for p in /dev/ttyACM* /dev/ttyUSB*; do
      if [[ -e "$p" ]]; then
        port="$p"
        break
      fi
    done
  fi
  if [[ -z "$port" ]]; then
    echo "No serial port provided and none found under /dev/ttyACM* or /dev/ttyUSB*."
    echo "Run with: $0 live /dev/ttyACM0 or use 'sim' to test without hardware: $0 sim 10"
    exit 1
  fi
  .venv/bin/python tools/serial_logger.py --port "$port" --out "$out" --live
elif [[ "$cmd" == "sim" ]]; then
  dur=${2:-10}
  .venv/bin/python tools/serial_logger.py --simulate --duration "$dur" --out "$out" --port /dev/null
else
  echo "Usage: $0 (live|sim) [port or duration] [out]"
  exit 2
fi
