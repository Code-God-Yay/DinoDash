# Update Log — Recent Changes

This file summarizes recent changes added to the Dino_Game project and how to exercise them.

## 2026-01-14 — Preview video + CI & tests

- Added `scripts/generate_preview_video.sh` — uses `ffmpeg` to generate `assets/videos/preview.mp4` from `assets/images/preview.png` (6s MP4 with gentle pan).
- Added a small placeholder `assets/videos/preview.mp4` to ensure web smoke tests run successfully in CI and locally.
- CI updated (`.github/workflows/ci.yml`) to install `ffmpeg`, run the preview generator, copy the generated file into `web/assets/videos/preview.mp4`, and upload it as an artifact for tests.
- Playwright smoke tests (in `web/tests/`) added to validate hero preview and download links.
- Added `scripts/create_placeholder_preview.py` helper that writes a tiny placeholder MP4 if needed.

## Other notable additions

- Crash logger (`src/crash_logger.py`) writes JSON crash reports to `logs/crashes` and is registered in `Dino.py`.
- Leaderboard client (`src/leaderboard_client.py`) with tests and integration changes in `src/game_manager.py`.
- Settings UI overlay and persistence (config.json) with tests.
- DMG packaging script: `scripts/make_dmg.sh` (macOS).

Refer to `README.md` for usage examples and `web/PLAYWRIGHT.md` for Playwright setup and local test instructions.