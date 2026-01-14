import io
import os

import pygame
import pytest

from src.asset_manager import AssetManager


def test_load_cached_asset(tmp_path, monkeypatch):
    # Prepare cached sound file
    base = tmp_path / "assets"
    (base / "cache").mkdir(parents=True)
    cache_file = base / "cache" / "sound_jump_sound.wav"
    cache_file.write_bytes(b"RIFF....WAVEfmt ")

    mgr = AssetManager(asset_dir=str(base))

    # Monkeypatch pygame.mixer.Sound to avoid initializing actual audio device
    class DummySound:
        def __init__(self, *args, **kwargs):
            self.args = args

    monkeypatch.setattr(pygame.mixer, "Sound", DummySound)

    sound = mgr.load_sound("jump_sound")
    assert sound is not None


def test_load_music_from_cache(tmp_path):
    base = tmp_path / "assets"
    (base / "cache").mkdir(parents=True)
    cache_file = base / "cache" / "music_bg_loop.mp3"
    cache_file.write_bytes(b"MOCKMP3DATA")

    mgr = AssetManager(asset_dir=str(base))
    path = mgr.load_music("bg_loop")
    assert path is not None
    assert os.path.exists(path)
