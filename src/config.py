# ============================================
# Configuration Manager - Dino Runner v2.0
# ============================================

import json
import os
from typing import Any, Dict

class ConfigManager:
    """Manages game configuration with file persistence"""
    
    def __init__(self, config_file: str = 'config.json'):
        self.config_file = config_file
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load config from file or create default"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading config: {e}, using defaults")
                return self._get_default_config()
        return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            'game': {
                'width': 1200,
                'height': 600,
                'target_fps': 60,
                'default_mode': 'normal'
            },
            'physics': {
                'gravity': 0.8,
                'jump_power': -13,
                'max_fall_speed': 20
            },
            'difficulty': {
                'current_mode': 'normal',
                'difficulty_level': 2
            },
            'graphics': {
                'sprite_size_dino': 64,
                'sprite_size_cactus': 40,
                'show_hitboxes': False
            },
            'sound': {
                'enabled': True,
                'music_volume': 0.7,
                'sfx_volume': 0.8
            },
            'gameplay': {
                'auto_spawn': True,
                'show_fps': False,
                'difficulty_scaling': True
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get config value by dot-notation path"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default
    
    def set(self, key: str, value: Any) -> None:
        """Set config value by dot-notation path"""
        keys = key.split('.')
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        self.save()
    
    def save(self) -> None:
        """Save config to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=4)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def set_game_mode(self, mode: str) -> bool:
        """Set current game mode"""
        from .constants import GAME_MODES
        if mode in GAME_MODES:
            self.set('difficulty.current_mode', mode)
            self.set('difficulty.difficulty_level', GAME_MODES[mode]['difficulty_level'])
            return True
        return False
    
    def get_game_mode_config(self) -> Dict[str, Any]:
        """Get current game mode configuration"""
        from .constants import GAME_MODES, DEFAULT_MODE
        mode = self.get('difficulty.current_mode', DEFAULT_MODE)
        return GAME_MODES.get(mode, GAME_MODES[DEFAULT_MODE])
    
    def reset_to_defaults(self) -> None:
        """Reset to default configuration"""
        self.config = self._get_default_config()
        self.save()
    
    def get_all(self) -> Dict[str, Any]:
        """Get entire config dictionary"""
        return self.config.copy()
    
    def __repr__(self) -> str:
        return f"ConfigManager(file={self.config_file})"
