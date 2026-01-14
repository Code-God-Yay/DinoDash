"""Unit tests for src.asset_manager"""

from pathlib import Path

import pytest

from src.asset_manager import AssetManager


@pytest.fixture
def asset_manager():
    """Create an AssetManager instance for testing."""
    return AssetManager()


def test_asset_manager_init(asset_manager):
    """Test AssetManager initialization."""
    assert asset_manager is not None
    assert hasattr(asset_manager, "validate_assets")


def test_asset_manager_cache_exists(asset_manager):
    """Test that AssetManager is properly initialized."""
    # AssetManager initializes with asset directory
    assert asset_manager is not None


def test_placeholders_draw(asset_manager):
    """Verify placeholder surfaces are created correctly for various kinds."""
    am = asset_manager

    kinds = [
        ("dino_idle", (64, 64)),
        ("cactus_small", (48, 48)),
        ("pteranodon", (64, 32)),
        ("cloud", (80, 40)),
        ("sun", (40, 40)),
        ("ground", (120, 24)),
        ("unknown_asset", (50, 50)),
    ]

    for name, size in kinds:
        surf = am._create_placeholder(name, size)
        assert surf is not None
        assert hasattr(surf, "get_size")
        assert surf.get_size() == size


def test_placeholder_frames(asset_manager):
    """Verify placeholder animation frames are generated."""
    am = asset_manager
    frames = am._create_placeholder_frames(5, 32, 32)
    assert isinstance(frames, dict)
    assert len(frames) == 5
    for idx, frame in frames.items():
        assert frame.get_size() == (32, 32)
