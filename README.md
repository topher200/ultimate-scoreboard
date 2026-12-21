# LED Scoreboard

A wireless scoreboard for Ultimate, built on an Adafruit MatrixPortal S3 driving a 64x32 LED matrix.

## Usage

| Button | Action |
|--------|--------|
| Left | +1 left score |
| Right | +1 right score |
| Both held ~1s | Reset scores to 0-0 (undoable) |
| Hold Left, tap Right | Toggle gender matchup |
| Hold Right, tap Left | Undo last point |
| Both held ~5s | Restart into the legibility lab, or back to the scoreboard |

- **Team names** are set from a web page that the board serves. When the board joins Wi-Fi, it shows a QR code for the page, with the page's address below it. Scan the code, or type the address into a browser, on a phone on the same network. Then enter the names and tap Save. Saving or pressing any button hides the QR code; that press does nothing else. Each restart sets the names back to AWAY and HOME. The board keeps the border settings across reboots. The board joins Wi-Fi only when it starts; to join again, turn it off and on.
- **Phone notification.** When the board starts the page, it posts `{"url": "<page link>"}` to the notification webhook URL saved on the page, if there is one. A Home Assistant automation with a webhook trigger can send that link to your phone as a notification that opens the page.
- **Gender matchup** cycles automatically (WMP2 → MMP1 → MMP2 → WMP1). Use the toggle chord to switch whether the first point starts as WMP or MMP.
- **Border** frames the screen in magenta for WMP points, and stays dark next to the team names. After each score, its dashes rotate for a short time. Checkboxes on the settings page turn the WMP border off, turn on a cyan border for MMP points, or turn off the rotation.
- **Timing dots** appear after each score and fade out — a visual indicator that the score was registered.

## Legibility Lab

The lab shows test screens on the board and records votes from a phone, so you can find the colors, font, and layout that read best from across the field. Hold both buttons for about 5 seconds to restart into the lab, and again to go back. Run it in the simulator with `just sim-lab`.

[docs/legibility-lab.md](docs/legibility-lab.md) has the results of every round so far, and how to run and write a round.

## Board Setup

- connect the board to USB
- install firmware from https://circuitpython.org/board/adafruit_matrixportal_s3/
- add `settings.toml` to the root of the board (see below)
- `just install-packages-on-circuitpy`
- `just deploy` to copy project files to the board
- `just monitor` to see the serial output

After the first deploy, the board can write its own files, and the CIRCUITPY drive is read-only over USB. `just deploy` restarts the board in USB mode over serial, which keeps the drive writable over USB for one boot. If serial does not respond, start CircuitPython safe mode: press reset, then press it again while the status LED blinks yellow.

### settings.toml

```toml
CIRCUITPY_WIFI_SSID =  ""
CIRCUITPY_WIFI_PASSWORD = ""
MEMFAULT_PROJECT_KEY = ""
```

Leave out `MEMFAULT_PROJECT_KEY` to turn off updates over Wi-Fi.

The settings page uses port 81, so it does not conflict with the CircuitPython web workflow on port 80. A two-digit port keeps the QR code at its smallest size, 21x21, for every address, which leaves room for the address on one line below it.

## Development Setup

This project uses [uv](https://docs.astral.sh/uv/) for dependency management.

```bash
uv sync
```

For auto-deploy on file changes, install [watchexec](https://watchexec.github.io/):

```bash
brew install watchexec
```

## Just Command Runner

This project uses [just](https://github.com/casey/just) for running common development tasks.

To install just, visit the [installation
instructions](https://github.com/casey/just#installation). Example: `$ brew
install just`

Common commands:

- `just` - List all available commands
- `just lint` - Run linter and formatter to automatically fix issues
- `just test` - Run all tests
- `just ci` - Run linter and tests (CI check)
- `just simulator` (or `just sim`) - Run the local visual display simulator
- `just deploy` - Copy project files to CircuitPython board
- `just watch-deploy` - Watch for changes and auto-deploy to board

## Running Tests

This project includes tests that use fake hardware implementations to test the
code logic without requiring actual CircuitPython hardware.

### How to Run Tests

To run all tests:

```bash
just test
```

Or run specific test files directly:

```bash
uv run pytest tests/test_display_manager.py
uv run pytest tests/test_score_manager.py
```

### Fakes Directory

The `fakes/` directory contains mock implementations of CircuitPython hardware
components that allow testing without physical hardware:

- **`fakes/fake_matrixportal.py`** - Fake `MatrixPortal` and `Display` classes that mimic the hardware display interface
- **`fakes/fake_network.py`** - Fake Wi-Fi network and settings page server
- **`fakes/fake_displayio.py`** - Fake `displayio.Group` class for managing display elements
- **`fakes/fake_label.py`** - Fake `Label` class that mimics `adafruit_display_text.label.Label`
- **`fakes/__init__.py`** - Package exports for easy importing

## Local Development with Visual Simulator

You can run the application locally on your laptop with a visual display simulator that shows what the LED matrix would display. This is useful for testing new features and behaviors without physical hardware.

### Running the Simulator

To run the application with the visual display simulator:

```bash
just simulator
```

Or using the shorter alias:

```bash
just sim
```

This command will automatically install simulator dependencies if needed and then start the simulator. It will:

1. Open a Pygame window showing the 64x32 LED matrix display scaled up (1280x640 pixels)
2. Run the full application with fake hardware
3. Update the display in real-time as the application runs
4. Allow you to test all features without physical hardware
5. Serve the settings page from your laptop on port 81, or on port 8081 when the laptop does not allow port 81, and show its QR code

## Development Commands

### Linting and Formatting

Run linter and formatter to automatically fix issues:

```bash
just lint
```

### Deploy to CircuitPython board

```bash
just deploy
```

Or watch for changes and auto-deploy:

```bash
just watch-deploy
```

A USB deploy puts the app in the board's root directory. A board with a dev build does not update over Wi-Fi. To set up a board that does, deploy a released version: `just deploy 1.2.0`.

### Updates over Wi-Fi (OTA)

The board gets app updates from Memfault releases. Each time the board joins Wi-Fi at power-on, it asks Memfault for a newer release. If there is one, the board shows "Updating", installs the release, and restarts. The settings page and the lab page show the app version, or "dev" after a USB deploy. Updates change only the files in `src/`. To update CircuitPython or the libraries in `lib/`, use USB.

To publish a release, put `MEMFAULT_ORG_TOKEN`, `MEMFAULT_ORG`, and `MEMFAULT_PROJECT` in a `.env` file at the root of this repo, then run:

```bash
just release 1.2.0
```

Then activate it for the default cohort with `just activate 1.2.0`, or in the Memfault UI. Use a version that is newer than the last release. A new Memfault project rejects the board's update check until its first release exists.

The board keeps two app slots, and installs each update into the slot that is not running. The new release is on trial until it checks in with Memfault. If it crashes during its trial, the board goes back to the previous slot and skips that release from then on. Updates over Wi-Fi never change `boot.py`, `main.py`, `ota_loader.py`, or `safe_mode.py`; deploy those over USB.

### Telemetry

With `MEMFAULT_PROJECT_KEY` set, the board reports to Memfault after it joins Wi-Fi, again one minute after boot, and then every 15 minutes:

- **Reboots,** with the reason from the hardware, or "firmware update" before an OTA restart.
- **Crashes.** The app writes the traceback to `crash.txt`, and the next run uploads it as a Custom Data Recording.
- **Logs.** `src/log.py` prints each line and keeps the newest 100 for upload. Use `log()` in place of `print()` in `src/`.
- **Heartbeats,** with metrics such as `free_memory`, `wifi_rssi` and `points_scored`. Memfault keeps at most 100 heartbeats per device per day.

## Resources

The base of this project is
[Matrix Portal Scoreboard](https://learn.adafruit.com/matrix-portal-scoreboard/overview).
That code snippet is MIT licensed so this project is MIT licensed. We've heavily
modified it since then.
