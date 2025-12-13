"""
═══════════════════════════════════════════════════════════════════════════════
TEXTURE PACK MANAGER - THEME & VISUAL CUSTOMIZATION SYSTEM
═══════════════════════════════════════════════════════════════════════════════

Comprehensive texture and theme management system supporting multiple visual
styles and customization options for the Dino Runner game.

Features:
- Multiple texture packs (default, dark, neon, forest, ocean)
- Runtime texture pack switching without restart
- Persistent texture pack storage
- Theme validation and loading
- Color palette management
- Sprite filtering and modifications
- Accessibility color modes (colorblind support)
- Performance optimization for texture rendering
- Fallback mechanisms for missing assets

Author: Dino Runner Development Team
Version: 2.0.0
License: MIT
═══════════════════════════════════════════════════════════════════════════════
"""

import os
import pygame
import json
import logging
from typing import Dict, List, Optional, Tuple
from enum import Enum
from dataclasses import dataclass, field

from .constants import TEXTURE_PACKS

# ═══════════════════════════════════════════════════════════════════════════
# LOGGING CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════════
# ENUMERATIONS & DATA CLASSES
# ═══════════════════════════════════════════════════════════════════════════

class TexturePack(Enum):
    """Available texture pack identifiers"""
    DEFAULT = 'default'
    DARK = 'dark'
    NEON = 'neon'
    FOREST = 'forest'
    OCEAN = 'ocean'

class ColorblindMode(Enum):
    """Colorblind accessibility modes"""
    NORMAL = 'normal'
    DEUTERANOPIA = 'deuteranopia'  # Red-green (most common)
    PROTANOPIA = 'protanopia'      # Red-green variant
    TRITANOPIA = 'tritanopia'      # Blue-yellow

@dataclass
class TexturePackDefinition:
    """
    Complete definition of a texture pack.
    
    Attributes:
        pack_id: Unique identifier for pack
        name: Display name
        description: Pack description
        author: Pack creator
        version: Pack version
        colors: Color palette dictionary
        sprite_modifications: Dict of sprite modifications
        enabled: Whether pack is available
    """
    pack_id: str
    name: str
    description: str
    author: str
    version: str
    colors: Dict[str, Tuple[int, int, int]]
    sprite_modifications: Dict[str, Dict] = field(default_factory=dict)
    enabled: bool = True
    
    def validate(self) -> bool:
        """
        Validate texture pack definition.
        
        Returns:
            True if valid, False otherwise
        """
        # Check required colors - accept both 'background_color' and 'sky_color'
        required_colors = ['dino_color', 'obstacle_color', 'ground_color']

        for color in required_colors:
            if color not in self.colors:
                logger.warning(f"Missing color '{color}' in pack {self.pack_id}")
                return False

        # Background color can be 'background_color' or 'sky_color'
        if 'background_color' not in self.colors and 'sky_color' not in self.colors:
            logger.warning(f"Missing 'background_color' or 'sky_color' in pack {self.pack_id}")
            return False

        # Provide a fallback for 'text_color'
        if 'text_color' not in self.colors:
            # Fallback to 'font_color' or default to high-contrast white/black
            fallback_text = self.colors.get('font_color') or (255, 255, 255)
            self.colors['text_color'] = fallback_text
        
        # Validate color format
        for color_name, color_value in self.colors.items():
            if not isinstance(color_value, tuple) or len(color_value) != 3:
                logger.warning(f"Invalid color format for {color_name}")
                return False
            if not all(0 <= c <= 255 for c in color_value):
                logger.warning(f"Color values out of range for {color_name}")
                return False
        
        return True

@dataclass
class TextureCache:
    """
    Cache for loaded textures and processed sprites.
    
    Attributes:
        textures: Dict of loaded pygame surfaces
        sprite_cache: Dict of cached sprite modifications
        last_access: Timestamp of last access
    """
    textures: Dict[str, pygame.Surface] = field(default_factory=dict)
    sprite_cache: Dict[str, pygame.Surface] = field(default_factory=dict)
    last_access: Dict[str, float] = field(default_factory=dict)
    
    def clear(self):
        """Clear all cached textures"""
        self.textures.clear()
        self.sprite_cache.clear()
        self.last_access.clear()

# ═══════════════════════════════════════════════════════════════════════════
# COLOR TRANSFORMATION UTILITIES
# ═══════════════════════════════════════════════════════════════════════════

class ColorTransformer:
    """
    Utilities for color transformation and accessibility support.
    
    Handles colorblind mode conversion, brightness adjustment,
    and contrast enhancement.
    """
    
    @staticmethod
    def to_deuteranopia(color: Tuple[int, int, int]) -> Tuple[int, int, int]:
        """
        Convert color for deuteranopia (red-green colorblindness).
        
        This is the most common form of colorblindness (1% of population).
        
        Args:
            color: RGB color tuple
        
        Returns:
            Adjusted RGB color tuple
        """
        r, g, b = color
        # Simulate deuteranopia using transformation matrix
        r_new = int(0.625 * r + 0.375 * g)
        g_new = int(0.7 * r + 0.3 * g)
        b_new = b
        return (min(255, r_new), min(255, g_new), min(255, b_new))
    
    @staticmethod
    def to_protanopia(color: Tuple[int, int, int]) -> Tuple[int, int, int]:
        """
        Convert color for protanopia (red-green colorblindness variant).
        
        Args:
            color: RGB color tuple
        
        Returns:
            Adjusted RGB color tuple
        """
        r, g, b = color
        r_new = int(0.567 * r + 0.433 * g)
        g_new = int(0.558 * r + 0.442 * g)
        b_new = b
        return (min(255, r_new), min(255, g_new), min(255, b_new))
    
    @staticmethod
    def to_tritanopia(color: Tuple[int, int, int]) -> Tuple[int, int, int]:
        """
        Convert color for tritanopia (blue-yellow colorblindness).
        
        Very rare form affecting ~0.001% of population.
        
        Args:
            color: RGB color tuple
        
        Returns:
            Adjusted RGB color tuple
        """
        r, g, b = color
        r_new = int(0.95 * r + 0.05 * b)
        g_new = g
        b_new = int(0.433 * r + 0.567 * b)
        return (min(255, r_new), min(255, g_new), min(255, b_new))
    
    @staticmethod
    def apply_colorblind_mode(
        color: Tuple[int, int, int],
        mode: ColorblindMode
    ) -> Tuple[int, int, int]:
        """
        Apply colorblind mode transformation.
        
        Args:
            color: RGB color tuple
            mode: Colorblind mode to apply
        
        Returns:
            Transformed RGB color
        """
        if mode == ColorblindMode.NORMAL:
            return color
        elif mode == ColorblindMode.DEUTERANOPIA:
            return ColorTransformer.to_deuteranopia(color)
        elif mode == ColorblindMode.PROTANOPIA:
            return ColorTransformer.to_protanopia(color)
        elif mode == ColorblindMode.TRITANOPIA:
            return ColorTransformer.to_tritanopia(color)
        else:
            return color
    
    @staticmethod
    def adjust_brightness(
        color: Tuple[int, int, int],
        factor: float
    ) -> Tuple[int, int, int]:
        """
        Adjust color brightness.
        
        Args:
            color: RGB color tuple
            factor: Brightness factor (1.0 = normal, >1.0 = brighter, <1.0 = darker)
        
        Returns:
            Adjusted RGB color
        """
        r, g, b = color
        r_new = min(255, int(r * factor))
        g_new = min(255, int(g * factor))
        b_new = min(255, int(b * factor))
        return (r_new, g_new, b_new)
    
    @staticmethod
    def increase_contrast(
        color: Tuple[int, int, int],
        factor: float
    ) -> Tuple[int, int, int]:
        """
        Increase color contrast against middle gray.
        
        Args:
            color: RGB color tuple
            factor: Contrast factor (1.0 = normal, >1.0 = more contrast)
        
        Returns:
            Enhanced contrast RGB color
        """
        r, g, b = color
        # Use middle gray as reference
        r_new = int(128 + (r - 128) * factor)
        g_new = int(128 + (g - 128) * factor)
        b_new = int(128 + (b - 128) * factor)
        return (max(0, min(255, r_new)), max(0, min(255, g_new)), max(0, min(255, b_new)))

# ═══════════════════════════════════════════════════════════════════════════
# TEXTURE PACK MANAGER
# ═══════════════════════════════════════════════════════════════════════════

class TexturePackManager:
    """
    Central manager for texture packs and theme customization.
    
    Handles loading, switching, validating, and applying texture packs
    with support for colorblind modes and performance optimization.
    """
    
    # Class-level cache of available packs
    _pack_cache: Dict[str, TexturePackDefinition] = {}
    
    def __init__(self, default_pack: TexturePack = TexturePack.DEFAULT):
        """
        Initialize texture pack manager.
        
        Args:
            default_pack: Default texture pack to load
        """
        self.logger = logger
        self.current_pack: Optional[TexturePackDefinition] = None
        self.colorblind_mode: ColorblindMode = ColorblindMode.NORMAL
        self.texture_cache = TextureCache()
        self.use_high_contrast = False
        
        # Load available packs from constants
        self._load_available_packs()
        
        # Load default pack
        self.set_pack(default_pack)
    
    def _load_available_packs(self):
        """Load all available texture packs from constants"""
        for pack_id, pack_data in TEXTURE_PACKS.items():
            # Accept both nested 'colors' dict or top-level _color keys
            colors_dict = dict(pack_data.get('colors', {}))
            for k, v in pack_data.items():
                if k.endswith('_color') and k not in colors_dict:
                    colors_dict[k] = v

            pack_def = TexturePackDefinition(
                pack_id=pack_id,
                name=pack_data.get('name', pack_id),
                description=pack_data.get('description', ''),
                author=pack_data.get('author', 'Unknown'),
                version=pack_data.get('version', '1.0.0'),
                colors=colors_dict,
                sprite_modifications=pack_data.get('sprite_modifications', {}),
                enabled=pack_data.get('enabled', True)
            )
            
            if pack_def.validate():
                self._pack_cache[pack_id] = pack_def
                self.logger.info(f"Loaded texture pack: {pack_id}")
            else:
                self.logger.warning(f"Failed to validate texture pack: {pack_id}")
    
    def set_pack(self, pack: TexturePack) -> bool:
        """
        Switch to specified texture pack.
        
        Args:
            pack: Texture pack to switch to
        
        Returns:
            True if successful, False otherwise
        """
        pack_id = pack.value if isinstance(pack, TexturePack) else pack
        
        if pack_id not in self._pack_cache:
            self.logger.error(f"Texture pack not found: {pack_id}")
            return False
        
        pack_def = self._pack_cache[pack_id]
        
        if not pack_def.enabled:
            self.logger.warning(f"Texture pack disabled: {pack_id}")
            return False
        
        self.current_pack = pack_def
        self.texture_cache.clear()  # Clear cache on pack switch
        
        self.logger.info(f"Switched to texture pack: {pack_id}")
        return True
    
    def get_color(self, color_name: str) -> Optional[Tuple[int, int, int]]:
        """
        Get color from current texture pack with transformations applied.
        
        Args:
            color_name: Name of color to retrieve
        
        Returns:
            RGB color tuple or None if not found
        """
        if not self.current_pack:
            return None
        
        color = self.current_pack.colors.get(color_name)
        
        if color is None:
            self.logger.warning(f"Color not found: {color_name}")
            return None
        
        # Apply colorblind transformation
        color = ColorTransformer.apply_colorblind_mode(color, self.colorblind_mode)
        
        # Apply high contrast if enabled
        if self.use_high_contrast:
            color = ColorTransformer.increase_contrast(color, 1.3)
        
        return color
    
    def set_colorblind_mode(self, mode: ColorblindMode) -> bool:
        """
        Set colorblind accessibility mode.
        
        Args:
            mode: Colorblind mode to apply
        
        Returns:
            True if successful
        """
        self.colorblind_mode = mode
        self.texture_cache.clear()  # Clear cache when colors change
        self.logger.info(f"Colorblind mode set to: {mode.value}")
        return True
    
    def set_high_contrast(self, enabled: bool):
        """
        Enable/disable high contrast mode.
        
        Args:
            enabled: Whether to enable high contrast
        """
        self.use_high_contrast = enabled
        self.texture_cache.clear()
        self.logger.info(f"High contrast mode: {'enabled' if enabled else 'disabled'}")
    
    def get_available_packs(self) -> List[str]:
        """
        Get list of available texture pack IDs.
        
        Returns:
            List of enabled texture pack IDs
        """
        return [pack_id for pack_id, pack in self._pack_cache.items() if pack.enabled]
    
    def get_pack_info(self, pack_id: str) -> Optional[Dict]:
        """
        Get information about specific texture pack.
        
        Args:
            pack_id: Texture pack ID
        
        Returns:
            Pack info dictionary or None
        """
        pack = self._pack_cache.get(pack_id)
        if pack:
            return {
                'id': pack.pack_id,
                'name': pack.name,
                'description': pack.description,
                'author': pack.author,
                'version': pack.version,
                'enabled': pack.enabled
            }
        return None
    
    def save_preference(self, config_path: str = 'config.json') -> bool:
        """
        Save current texture pack preference to config.
        
        Args:
            config_path: Path to config file
        
        Returns:
            True if successful
        """
        try:
            config = {}
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    config = json.load(f)
            
            config['texture_pack'] = self.current_pack.pack_id if self.current_pack else 'default'
            config['colorblind_mode'] = self.colorblind_mode.value
            config['high_contrast'] = self.use_high_contrast
            
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            
            with open(config_path, 'w') as f:
                json.dump(config, f, indent=2)
            
            self.logger.info(f"Texture preferences saved to {config_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save texture preferences: {str(e)}")
            return False
    
    def load_preference(self, config_path: str = 'config.json') -> bool:
        """
        Load texture pack preference from config.
        
        Args:
            config_path: Path to config file
        
        Returns:
            True if successful
        """
        try:
            if not os.path.exists(config_path):
                return False
            
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            # Load texture pack preference
            pack_id = config.get('texture_pack', 'default')
            if pack_id in self._pack_cache:
                self.set_pack(TexturePack(pack_id))
            
            # Load colorblind mode
            mode_str = config.get('colorblind_mode', 'normal')
            try:
                mode = ColorblindMode(mode_str)
                self.set_colorblind_mode(mode)
            except ValueError:
                pass
            
            # Load high contrast preference
            self.set_high_contrast(config.get('high_contrast', False))
            
            self.logger.info(f"Texture preferences loaded from {config_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to load texture preferences: {str(e)}")
            return False

# ═══════════════════════════════════════════════════════════════════════════
# MODULE-LEVEL SINGLETON INSTANCE
# ═══════════════════════════════════════════════════════════════════════════

_texture_manager_instance: Optional[TexturePackManager] = None

def get_texture_manager() -> TexturePackManager:
    """
    Get or create the global texture manager instance.
    
    Returns:
        TexturePackManager singleton instance
    """
    global _texture_manager_instance
    
    if _texture_manager_instance is None:
        _texture_manager_instance = TexturePackManager()
    
    return _texture_manager_instance

def reset_texture_manager():
    """Reset texture manager singleton (useful for testing)"""
    global _texture_manager_instance
    _texture_manager_instance = None

if __name__ == '__main__':
    # Test texture manager
    manager = get_texture_manager()
    
    if manager.current_pack:
        print(f"Current pack: {manager.current_pack.pack_id}")
    else:
        print("Current pack: None")
    
    print(f"Available packs: {manager.get_available_packs()}")
    print(f"Dino color: {manager.get_color('dino_color')}")
    
    # Test switching packs
    manager.set_pack(TexturePack.DARK)
    if manager.current_pack:
        print(f"Switched to: {manager.current_pack.pack_id}")
    else:
        print("Switched to: None")
    
    print(f"Dino color: {manager.get_color('dino_color')}")
    
    # Test colorblind modes
    manager.set_colorblind_mode(ColorblindMode.DEUTERANOPIA)
    print(f"Colorblind mode applied: {manager.get_color('dino_color')}")
