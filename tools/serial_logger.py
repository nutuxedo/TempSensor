"""
Simple Serial logger and plotter for the TempSensor Arduino sketch.

Usage (beginner-friendly):
  1. Plug in your Arduino and find the serial port (e.g. /dev/ttyACM0).
  2. Install dependencies: pip install -r requirements.txt
  3. Run to capture to CSV:
       python tools/serial_logger.py --port /dev/ttyACM0 --out data.csv
  4. Run with live plotting:
       python tools/serial_logger.py --port /dev/ttyACM0 --out data.csv --live
  5. Export to Excel after run (or use --excel to write XLSX at the end):
       python tools/serial_logger.py --port /dev/ttyACM0 --out data.csv --excel

This script listens for lines starting with "METRIC:" as produced by the Arduino sketch.
Format expected: METRIC:millis,tC,tF,humidity
If non-METRIC lines are seen, the script will try to parse comma-separated numbers and
will timestamp them with the PC clock.

For testing without hardware, use --simulate which generates fake METRIC lines, and
--duration N to run the simulation for N seconds (0 means run until Ctrl-C).

"""

import argparse
import csv
import sys
import time
from datetime import datetime, timezone

import serial
import pandas as pd
import matplotlib.pyplot as plt


def parse_metric_line(line):
    # line expected like: METRIC:12345,25.3,77.5,53.2
    try:
        payload = line.split("METRIC:", 1)[1]
        parts = [p.strip() for p in payload.split(',')]
        if len(parts) >= 4:
            millis = int(parts[0])
            tempC = float(parts[1])
            tempF = float(parts[2])
            humi = float(parts[3])
            ts = datetime.now(timezone.utc)  # PC time (UTC) for convenience
            return {'timestamp': ts, 'millis': millis, 'tempC': tempC, 'tempF': tempF, 'humidity': humi}
    except Exception:
        return None
    return None


def main():
    parser = argparse.ArgumentParser(description='Serial logger for TempSensor')
    parser.add_argument('--port', required=True, help='Serial port (e.g. /dev/ttyACM0)')
    parser.add_argument('--baud', type=int, default=9600, help='Baud rate (default 9600)')
    parser.add_argument('--out', default='data.csv', help='CSV output file')
    parser.add_argument('--live', action='store_true', help='Show live plot while recording')
    parser.add_argument('--excel', action='store_true', help='Also write an Excel file at the end')
    parser.add_argument('--hide-humidity', action='store_true', help="Don't plot humidity in the live matplotlib window (still saved to CSV)")
    parser.add_argument('--local-time', action='store_true', help='Write timestamps to CSV in local system timezone instead of UTC')
    parser.add_argument('--simulate', action='store_true', help='Simulate incoming METRIC lines (no serial)')
    parser.add_argument('--duration', type=int, default=0, help='When used with --simulate, run for N seconds and exit (0 = forever)')
    args = parser.parse_args()

    ser = None
    if not args.simulate:
        try:
            ser = serial.Serial(args.port, args.baud, timeout=1)
        except serial.SerialException as e:
            print(f"Failed to open serial port {args.port}: {e}")
            sys.exit(1)
        print(f"Listening on {args.port} @ {args.baud} baud. Press Ctrl-C to stop.")

    fieldnames = ['timestamp', 'millis', 'tempC', 'tempF', 'humidity']
    buffer = []

    # Keep an in-memory DataFrame of everything seen so live plotting and final Excel
    # export use the same canonical source of data. Load existing CSV if present.
    try:
        df_all = pd.read_csv(args.out, parse_dates=['timestamp'])
        print(f'Loaded existing CSV with {len(df_all)} rows')
    except Exception:
        df_all = pd.DataFrame(columns=fieldnames)

    # For live plot
    if args.live:
        plt.ion()
        fig, ax = plt.subplots(figsize=(8,4))

    def flush_buffer():
        nonlocal buffer, df_all
        if not buffer:
            return
        df = pd.DataFrame(buffer)
        # Append to in-memory table
        df_all = pd.concat([df_all, df], ignore_index=True)
        # Append to CSV on disk (create file with header if missing)
        write_header = False
        try:
            with open(args.out, 'r'):
                write_header = False
        except FileNotFoundError:
            write_header = True
        df.to_csv(args.out, mode='a', header=write_header, index=False)
        buffer = []

    try:
        start_time = time.time()
        while True:
            # source a line either from serial or from simulation
            if args.simulate:
                # generate a fake METRIC line
                elapsed_ms = int((time.time() - start_time) * 1000)
                fake_temp = 20.0 + 5.0 * ((time.time() - start_time) % 6) / 6.0
                fake_temp_f = fake_temp * 9.0 / 5.0 + 32.0
                fake_humi = 40.0 + 10.0 * ((time.time() - start_time) % 5) / 5.0
                raw = f"METRIC:{elapsed_ms},{fake_temp:.2f},{fake_temp_f:.2f},{fake_humi:.2f}"
                time.sleep(0.5)
            else:
                raw = ser.readline().decode(errors='ignore').strip()
                if not raw:
                    continue

            print(raw)
            data = None
            if raw.startswith('METRIC:'):
                # Use system time (timezone-aware) instead of the Arduino millis timestamp for the CSV
                parsed = parse_metric_line(raw)
                if parsed:
                    # timestamp the record using either UTC or local time per --local-time
                    parsed['timestamp'] = datetime.now(timezone.utc) if not args.local_time else datetime.now().astimezone()
                    data = parsed
            else:
                parts = [p.strip() for p in raw.split(',')]
                try:
                    if len(parts) >= 3:
                        tempC = float(parts[0])
                        tempF = float(parts[1])
                        humi = float(parts[2])
                        data = {'timestamp': datetime.now(timezone.utc), 'millis': None, 'tempC': tempC, 'tempF': tempF, 'humidity': humi}
                except Exception:
                    pass

            if data:
                buffer.append(data)

            # flush to CSV periodically
            if len(buffer) >= 10:
                flush_buffer()

            # update live plot using in-memory DataFrame
            if args.live:
                df_plot = pd.concat([df_all, pd.DataFrame(buffer)]) if buffer else df_all
                # Convert timestamps to local timezone for plotting so axis matches system time
                try:
                    df_plot['timestamp'] = pd.to_datetime(df_plot['timestamp'])
                    df_plot['timestamp'] = df_plot['timestamp'].dt.tz_convert(None).dt.tz_localize('UTC').dt.tz_convert(tz=None) if hasattr(df_plot['timestamp'].dt, 'tz_convert') else pd.to_datetime(df_plot['timestamp'])
                except Exception:
                    # If conversion fails, continue with original timestamps
                    pass
                if not df_plot.empty:
                    try:
                        ax.clear()
                        ax.plot(df_plot['timestamp'], df_plot['tempC'], label='Temp C')
                        if not args.hide_humidity:
                            ax.plot(df_plot['timestamp'], df_plot['humidity'], label='Humidity')
                        ax.legend()
                        plt.xticks(rotation=25)
                        plt.tight_layout()
                        plt.pause(0.01)
                    except Exception:
                        # plotting can fail if timestamps are not parsed; ignore for now
                        pass

            # stop condition for simulate
            if args.simulate and args.duration > 0 and (time.time() - start_time) >= args.duration:
                print('Simulation duration reached, exiting')
                break

    except KeyboardInterrupt:
        print('\nStopping and flushing remaining data...')
    finally:
        if buffer:
            df = pd.DataFrame(buffer)
            write_header = False
            try:
                with open(args.out, 'r'):
                    write_header = False
            except FileNotFoundError:
                write_header = True
            df.to_csv(args.out, mode='a', header=write_header, index=False)
        if args.excel:
            try:
                df_all = pd.read_csv(args.out, parse_dates=['timestamp'])
                excel_name = args.out.rsplit('.',1)[0] + '.xlsx'
                df_all.to_excel(excel_name, index=False)
                print(f'Wrote Excel file: {excel_name}')
            except Exception as e:
                print(f'Failed to write Excel file: {e}')
        if ser:
            ser.close()


if __name__ == '__main__':
    main()
