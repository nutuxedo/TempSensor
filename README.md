# TempSensor — Arduino DHT11 demo with Python logger

This small project reads temperature and humidity from a DHT11 sensor and toggles two LEDs.
I've added a machine-readable `METRIC:` line to the Arduino sketch and included a simple Python
script to capture, plot, and export readings.

Files in this workspace:
- `TempSensor/TempSensor.ino` — Arduino sketch (emits `METRIC:` lines).
- `tools/serial_logger.py` — Beginner-friendly Python script to read Serial, save CSV, show live plot, and export Excel.
- `requirements.txt` — Python packages to install.
- `scripts/run_logger.sh` — Small launcher helper (created by the assistant).

## Quick start (Linux)

1. Create and activate the workspace venv:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

2. Identify your Arduino serial port (e.g. `/dev/ttyACM0`).

3. Run the logger with a live plot (replace port as needed):

```bash
# Using the workspace venv
.venv/bin/python tools/serial_logger.py --port /dev/ttyACM0 --out data.csv --live
```

Press Ctrl-C to stop. The script writes `data.csv` and can also write `data.xlsx` with `--excel`.

Launcher helper
----------------
There is a tiny launcher script at `scripts/run_logger.sh` so you can run the logger with a memorable command.

### Examples:

Run live plot (replace serial port if needed):

```bash
./scripts/run_logger.sh live /dev/ttyACM0 data.csv
```

Run a 30-second simulated session (no Arduino):

```bash
./scripts/run_logger.sh sim 30 test.csv
```

Local time vs UTC
------------------
- By default the logger stores timestamps in UTC in the CSV (recommended). This avoids ambiguity when combining datasets across machines.
- Use `--local-time` to write timestamps in your system local timezone. The live plot will show times in your local timezone regardless.

Example to store local timestamps:

```bash
.venv/bin/python tools/serial_logger.py --port /dev/ttyACM0 --out data.csv --live --local-time
```

Tips and troubleshooting
------------------------
- If you get a permission error opening `/dev/ttyACM0`, add your user to the `dialout` group or run the script with sudo.
- For remote machines, use X forwarding (`ssh -X`) to see the matplotlib window, or use the `--simulate` flag to test without hardware.
