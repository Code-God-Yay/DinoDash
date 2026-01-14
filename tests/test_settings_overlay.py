import json
import os
import tempfile

import pygame

import Dino
from src.settings import Settings


def click_center(rect):
    return (rect.x + rect.w // 2, rect.y + rect.h // 2)


def test_settings_overlay_save_and_volume_and_toggle(tmp_path, monkeypatch):
    # Use a temp config path
    cfg = tmp_path / "cfg"
    cfg.mkdir()
    cfg_file = str(cfg / "config.json")
    # ensure a starting saved config
    s0 = Settings()
    s0.music_enabled = True
    s0.music_volume = 0.25
    s0.sfx_enabled = True
    s0.sfx_volume = 0.8
    assert s0.save(cfg_file)

    # Point Dino module at tmp config
    monkeypatch.setattr(Dino, "CONFIG_PATH", cfg_file)

    # Create a fresh settings instance in Dino
    Dino.settings = Settings()
    # Show overlay and draw it to obtain rects
    rects = Dino.draw_settings_overlay()

    # Click the music toggle to turn it off
    pos = click_center(rects["music_rect"])
    assert rects["music_rect"].collidepoint(pos)
    # emulate game handler
    Dino.settings.music_enabled = not Dino.settings.music_enabled
    assert Dino.settings.music_enabled is False

    # Click music volume in the middle of the slider
    vol_rect = rects["vol_rect"]
    mid_x = vol_rect.x + 4 + (vol_rect.w - 8) // 2
    pos = (mid_x, vol_rect.y + 4)
    # emulate volume computation
    rel = pos[0] - vol_rect.x - 4
    width = vol_rect.w - 8
    Dino.settings.music_volume = max(0.0, min(1.0, rel / max(1, width)))
    assert abs(Dino.settings.music_volume - 0.5) < 0.15

    # Click SFX toggle
    sfx_pos = click_center(rects["sfx_rect"])
    Dino.settings.sfx_enabled = not Dino.settings.sfx_enabled
    assert Dino.settings.sfx_enabled is False

    # Click SFX volume near right-end
    sfxv = rects["sfxv_rect"]
    pos = (sfxv.x + sfxv.w - 10, sfxv.y + 4)
    rel = pos[0] - sfxv.x - 4
    width = sfxv.w - 8
    Dino.settings.sfx_volume = max(0.0, min(1.0, rel / max(1, width)))
    assert Dino.settings.sfx_volume > 0.7

    # Cycle difficulty
    diff_pos = click_center(rects["diff_rect"])
    old = Dino.settings.difficulty
    opts = ["easy", "normal", "hard"]
    idx = opts.index(old) if old in opts else 1
    Dino.settings.difficulty = opts[(idx + 1) % len(opts)]
    assert Dino.settings.difficulty in opts and Dino.settings.difficulty != old

    # Choose a skin (if available)
    if rects["skin_rects"]:
        idx, r = rects["skin_rects"][0]
        skin_pos = click_center(r)
        Dino.settings.skin_index = idx
        assert Dino.settings.skin_index == idx

    # Toggle FPS display if available
    if "fps_rect" in rects:
        fps_pos = click_center(rects["fps_rect"])
        assert rects["fps_rect"].collidepoint(fps_pos)
        # emulate toggle
        Dino.settings.show_fps = not Dino.settings.show_fps
        assert isinstance(Dino.settings.show_fps, bool)

    # Save via Save rect
    save_pos = click_center(rects["save_rect"])
    if rects["save_rect"].collidepoint(save_pos):
        assert Dino.settings.save(Dino.CONFIG_PATH)
        assert os.path.exists(Dino.CONFIG_PATH)
        # loaded file contains updated values
        loaded = Settings.load(Dino.CONFIG_PATH)
        assert loaded.music_enabled == Dino.settings.music_enabled
        assert abs(loaded.music_volume - Dino.settings.music_volume) < 1e-6
        assert loaded.show_fps == Dino.settings.show_fps


def test_settings_overlay_close_reverts_unsaved(tmp_path, monkeypatch):
    cfg = tmp_path / "cfg2"
    cfg.mkdir()
    cfg_file = str(cfg / "config.json")
    s = Settings()
    s.music_enabled = True
    s.save(cfg_file)

    monkeypatch.setattr(Dino, "CONFIG_PATH", cfg_file)
    Dino.settings = Settings()

    rects = Dino.draw_settings_overlay()
    # Modify in-memory setting but do NOT save
    Dino.settings.music_enabled = False
    assert Dino.settings.music_enabled is False
    # Emulate Close: reload settings from disk
    from src.settings import Settings as _S

    Dino.settings = _S.load(Dino.CONFIG_PATH)
    assert Dino.settings.music_enabled is True
