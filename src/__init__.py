# ============================================
# Package Initializer - Dino Runner v2.0
# ============================================

__version__ = "2.0.0"
__author__ = "Dino Runner Development Team"
__description__ = "Professional multi-platform dinosaur runner game with difficulty system"

from .constants import (
    GAME_MODES,
    STATE_MENU,
    STATE_PLAYING,
    STATE_PAUSED,
    STATE_GAMEOVER,
)
from .config import ConfigManager
from .asset_manager import AssetManager
from .game_manager import GameManager
from .ui_manager import UIManager
from .tutorial import TutorialManager

__all__ = [
    'ConfigManager',
    'AssetManager',
    'GameManager',
    'UIManager',
    'TutorialManager',
    'GAME_MODES',
    'STATE_MENU',
    'STATE_PLAYING',
    'STATE_PAUSED',
    'STATE_GAMEOVER'
]
