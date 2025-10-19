## Quick context

Small single-file Arduino demo. The sketch reads a DHT11 temperature/humidity sensor and toggles two indicator LEDs. Main file: `TempSensor/TempSensor.ino`.

Key facts an AI should know before editing or generating code:
- Hardware mapping: data pin named in code (DHT11) is on pin 2; two LEDs are on pins 7 (RED) and 8 (GREEN).
- Serial output: 9600 baud; loop uses a 2-second delay between reads.
- Dependency: the code uses a DHT sensor library (install via Arduino Library Manager or run `arduino-cli lib install "DHT sensor library"`).

What the project does (short)
- Reads humidity and temperature (C/F) from a DHT11 sensor and prints human-readable lines over Serial.
- When temperature in Celsius reaches 30 or above, RED LED is lit; otherwise GREEN LED is lit.

Files to reference
- `TempSensor/TempSensor.ino` — single source of truth for behavior, pins, timings, and serial logging.

Build and upload (Linux / zsh)
- Arduino IDE: open the sketch and use the IDE to compile/upload.
- arduino-cli (headless): from repo root:

```bash
# replace FQBN with your board, e.g. arduino:avr:uno
arduino-cli compile --fqbn arduino:avr:uno TempSensor
arduino-cli upload -p /dev/ttyACM0 --fqbn arduino:avr:uno TempSensor
arduino-cli monitor -p /dev/ttyACM0
```

Project-specific conventions
- Single-file sketch layout: keep things inside the single `.ino` unless explicitly asked to refactor.
- Configuration uses top-of-file macros / named constants. When adding new pins, follow the same pattern and add a short header comment.
- Serial output is human-facing; if machine-readable metrics are needed, add a separate line prefixed with `METRIC:` and keep human lines intact.
- Sensor read pattern uses NaN checks to detect failed reads; preserve the `isnan()` usage pattern.

Integration and dependencies
- DHT sensor library (install via Library Manager or `arduino-cli lib install "DHT sensor library"`). No other external services used.

Immediate gotchas for an AI editing the project
- LED pins must be configured with pin mode before using digitalWrite; the sketch was updated to add those pinMode calls.
- The sketch assumes a DHT11 sensor. If you swap sensor models (DHT22, etc.) update the constructor and thresholds accordingly.
- The code blocks the loop with a 2-second delay. For multi-sensor or responsive systems prefer non-blocking timing using `millis()`.

Examples from the code
- Pin mapping examples live at the top of the sketch (DHT on pin 2, RED LED on 7).
- Sensor read & validation pattern: `float humi = dht11.readHumidity(); if (isnan(humi)) { /* handle */ }`.

Edit rules for AI agents
- Preserve the single-file sketch structure unless the user requests a refactor.
- When changing hardware-affecting values (pins, thresholds) add a short header comment explaining the change and why.
- Don't change Serial baud rate or default pin numbers without confirmation — these may match the user's wiring.

If you want variants (non-blocking timing, smoothing/filtering of readings, or machine-readable metrics), tell me which and I will add a branch-ready patch.
## Quick context

This repository is a single Arduino sketch that reads a DHT11 temperature/humidity sensor and toggles two LEDs based on temperature thresholds. The main sketch is `TempSensor/TempSensor.ino`.

Key facts an AI should know before editing or generating code:
- Hardware: DHT11 data pin is defined as `DHT11_PIN` (pin 2). Two indicator LEDs are on pins 7 (RED) and 8 (GREEN).
- Runtime: Serial output runs at 9600 baud and the loop delays 2000 ms between readings.
- Dependency: the sketch includes `DHT.h` (install a DHT sensor library via the Arduino Library Manager; e.g., "DHT sensor library" by Adafruit and, if required, "Adafruit Unified Sensor").

## Quick context

This repository is a single Arduino sketch that reads a DHT11 temperature/humidity sensor and toggles two LEDs based on temperature thresholds. The main sketch is `TempSensor/TempSensor.ino`.

Key facts an AI should know before editing or generating code:
- Hardware: DHT11 data pin is defined as `DHT11_PIN` (pin 2). Two indicator LEDs are on pins 7 (RED) and 8 (GREEN).
- Runtime: Serial output runs at 9600 baud and the loop delays 2000 ms between readings.
- Dependency: the sketch includes `DHT.h` (install a DHT sensor library via the Arduino Library Manager; e.g., "DHT sensor library" by Adafruit and, if required, "Adafruit Unified Sensor").

## What this project does (big picture)

- Reads humidity and temperature (C/F) from a DHT11 sensor.
- Prints human-friendly status lines to the serial monitor.
- If temperature (C) >= 30, lights the RED LED and suggests cooling; otherwise the GREEN LED is lit.

Why it is structured this way
- This is a minimal single-file Arduino sketch intended for learning and demonstration (see the tutorial URL commented at the top of the sketch). It favors clarity over scalability: all configuration is top-level `#define`s and logic lives in `loop()`.

## Files to reference when making changes
- `TempSensor/TempSensor.ino` — single source of truth for behavior, pins, timings, and serial logging.

## Build / upload / debugging workflows (how a developer runs this)

Typical flows on Linux (zsh):

1) Arduino IDE: open `TempSensor/TempSensor.ino`, compile and upload normally.

2) arduino-cli (headless / CI-friendly). From the repo root (the folder that contains `TempSensor/`):

```bash
# compile (use the correct FQBN for your board, e.g. arduino:avr:uno)
arduino-cli compile --fqbn arduino:avr:uno TempSensor

# upload (replace /dev/ttyACM0 with your serial port)
arduino-cli upload -p /dev/ttyACM0 --fqbn arduino:avr:uno TempSensor

# open serial monitor (or use screen/cu/minicom)
arduino-cli monitor -p /dev/ttyACM0
```

If you don't know the serial port, check `dmesg` after plugging in or list `/dev/ttyACM*` and `/dev/ttyUSB*`.

## Project-specific conventions and patterns

- Single-sketch layout: keep everything in `TempSensor/TempSensor.ino` unless you intentionally refactor into `.h`/`.cpp` files for reuse.
- Pin and constant configuration are declared at the top using `#define` (e.g. `DHT11_PIN`, `REDLED_PIN`, `GRNLED_PIN`). Follow this pattern when adding new pins or constants.
- Serial logs are plain `Serial.print`/`println` lines intended for human consumption. When adding machine-parsable output, keep the human lines but add a stable, parseable prefix (e.g., `METRIC:`) on a new line.
- Sensor reads use `isnan()` checks to detect failures — preserve that pattern when adding more sensors.

## Integration and dependencies

- DHT sensor library (included via `#include "DHT.h"`). Add the library via Library Manager or `arduino-cli lib install "DHT sensor library"`.
- No other external services or network integrations are present.

## Gotchas and immediate issues an AI should watch for

- pinMode is not set for the LED pins in the current sketch. The sketch still calls `digitalWrite()` on pins 7 and 8; to reliably control LEDs set `pinMode(REDLED_PIN, OUTPUT); pinMode(GRNLED_PIN, OUTPUT);` in `setup()`.
- The sketch assumes a DHT11 sensor type (via `DHT dht11(DHT11_PIN, DHT11);`). When changing sensors (DHT22/etc.), update the constructor and thresholds.
- Timing: the code blocks the loop using `delay(2000)`. If you add additional sensors or non-blocking logic, prefer millis-based scheduling.

## Examples from the codebase to follow
- Pin definitions: `#define DHT11_PIN 2` and LEDs `#define REDLED_PIN 7`.
- Sensor read & validation block (use same isnan pattern):
  - `float humi = dht11.readHumidity();` then `if (isnan(humi)) {...}`

## Edit rules for AI agents

- Preserve the single-file sketch structure unless the user explicitly requests refactoring into separate files.
- When making changes that affect hardware (pins, thresholds), add a short comment in the sketch header documenting the change and why.
- Don't change Serial baud rate or pin numbers without confirming — these are likely tied to the user's wiring and expectations.

If something here is unclear or you'd like me to include additional examples (e.g., arduino-cli setup steps for your exact board FQBN), tell me which board and I will update the instructions.

## Know this
The user is an beginner and is really interested to know this and if doing tasks, please explain it simply but not too simple and also add references online if needed or if the user asks so they can have the opportunity to learn