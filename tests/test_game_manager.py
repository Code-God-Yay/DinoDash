"""Unit tests for src.game_manager"""

import pytest

from src.game_manager import GameManager, GameObject


def test_gameobject_init():
    """Test GameObject initialization."""
    obj = GameObject(x=10, y=20, width=30, height=40)
    assert obj.x == 10
    assert obj.y == 20
    assert obj.width == 30
    assert obj.height == 40


def test_gameobject_basic():
    """Test GameObject basic properties."""
    obj = GameObject(x=0, y=0, width=10, height=10)
    # Check basic attributes are accessible
    assert obj.x == 0
    assert obj.y == 0


def test_game_manager_init():
    """Test GameManager initialization with required args."""
    gm = GameManager(screen_width=800, screen_height=600)
    assert gm is not None
    assert hasattr(gm, "dino")
    assert hasattr(gm, "score")
    assert gm.score == 0
