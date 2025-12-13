# Debug Guide - Dino Runner

## Quick Start

### Enable Debug Mode

Run the game with debug console enabled:

```bash
python3 main.py --debug
```

Or with the legacy entry point:

```bash
python3 Dino.py --debug
```

### In-Game Debug Console

Once the game is running with `--debug`:

- Press **`d`** to toggle the debug console overlay
- Console displays:
  - **FPS**: Real-time frames per second (averaged over 60 frames)
  - **Uptime**: Total seconds since game start
  - **Variables**: Watched variables (customizable)
  - **Recent Logs**: Last 5 log entries

## Example Usage

### Add Debug Logging to Your Code

```python
from src.debug_console import debug_log, debug_watch

# Log a message
debug_log("Player jumped!", level="INFO")

# Watch a variable during gameplay
debug_watch("player_height", dino_rect.height)
debug_watch("obstacle_count", len(obstacles))
```

### Enable File Logging

Debug logs are automatically saved to `logs/debug.log` when running with `--debug`.

View logs:

```bash
tail -f logs/debug.log
```

## Unit Testing

Run all tests:

```bash
python3 -m pytest -v
```

Run specific test file:

```bash
python3 -m pytest tests/test_debug_console.py -v
```

Run with coverage:

```bash
python3 -m pytest --cov=src tests/
```

## Virtual Environment Setup

Create a fresh Python environment with all dependencies:

```bash
bash scripts/create_venv.sh
source .venv/bin/activate
```

Run tests in venv:

```bash
bash scripts/run_tests.sh
```

## Files Added/Modified

- **`src/debug_console.py`** — Main debug console module with logging, FPS tracking, and variable watching
- **`main.py`** — Added `--debug` CLI flag and debug overlay rendering
- **`Dino.py`** — Added `--debug` CLI flag support
- **`tests/test_debug_console.py`** — Unit tests for debug console
- **`tests/test_asset_manager.py`** — Asset manager tests
- **`tests/test_game_manager.py`** — Game manager tests
- **`pytest.ini`** — Pytest configuration
- **`scripts/create_venv.sh`** — Virtual environment creation helper
- **`scripts/run_tests.sh`** — Test runner script

## Performance

Debug console has minimal overhead:
- FPS calculation: O(1) average time
- Variable watching: O(n) where n = number of watched variables (typically < 10)
- File logging: Non-blocking (async-safe)

## Troubleshooting

### Debug console doesn't appear

1. Make sure you started with `--debug` flag
2. Press `d` key to toggle visibility
3. Check that you're not in a menu state (debug overlay only shows during gameplay)

### Logs not appearing

1. Verify `logs/` directory exists or will be created
2. Check file permissions: `ls -la logs/`
3. Restart with `--debug` flag

### Tests failing

1. Ensure all dependencies are installed: `pip install -r requirements.txt`
2. Check Python version: `python3 --version` (3.10+ required)
3. Run with verbose output: `python3 -m pytest -vv`

## Next Steps

- Add custom watches for in-game events
- Integrate with remote telemetry (optional)
- Use debug info for performance profiling
- Extend overlay with custom metrics
