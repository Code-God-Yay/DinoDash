import json
import os
import tempfile

from src.settings import Settings


def test_settings_save_and_load(tmp_path):
    cfg = tmp_path / "cfg"
    cfg.mkdir()
    path = str(cfg / "config.json")

    s = Settings()
    s.music_enabled = False
    s.music_volume = 0.5
    s.difficulty = "hard"
    s.skin_index = 2

    assert s.save(path)
    assert os.path.exists(path)

    with open(path, "r") as f:
        data = json.load(f)
    assert data["music_enabled"] is False
    assert data["music_volume"] == 0.5
    assert data["difficulty"] == "hard"

    loaded = Settings.load(path)
    assert loaded.music_enabled is False
    assert abs(loaded.music_volume - 0.5) < 1e-9
    assert loaded.difficulty == "hard"
    assert loaded.skin_index == 2
    # Test FPS flag persistence
    s.show_fps = True
    assert s.save(path)
    loaded2 = Settings.load(path)
    assert loaded2.show_fps is True
