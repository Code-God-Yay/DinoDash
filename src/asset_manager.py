# ============================================
# Asset Manager - Dino Runner v2.0
# ============================================

import os
import pygame
from typing import Dict, Optional, List, Tuple
from PIL import Image
import io

class AssetManager:
    """Manages game assets with texture sheet support"""
    
    def __init__(self, asset_dir: str = 'assets'):
        self.asset_dir = asset_dir
        self.sprites = {}
        self.sounds = {}
        self.texture_sheets = {}
        self.fallback_cache = {}
        self._ensure_directories()
    
    def _ensure_directories(self) -> None:
        """Create asset directories if they don't exist"""
        for subdir in ['sprites', 'sounds', 'sheets']:
            path = os.path.join(self.asset_dir, subdir)
            os.makedirs(path, exist_ok=True)
    
    def load_sprite(self, name: str, size: Tuple[int, int] = None) -> pygame.Surface:
        """Load sprite from file or create placeholder"""
        cache_key = f"{name}_{size}"
        
        if cache_key in self.sprites:
            return self.sprites[cache_key]
        
        sprite_path = os.path.join(self.asset_dir, 'sprites', f"{name}.png")
        
        try:
            if os.path.exists(sprite_path):
                surface = pygame.image.load(sprite_path)
                if size:
                    surface = pygame.transform.scale(surface, size)
                self.sprites[cache_key] = surface
                return surface
        except Exception as e:
            print(f"Error loading sprite {name}: {e}")
        
        # Create placeholder
        placeholder = self._create_placeholder(name, size)
        self.sprites[cache_key] = placeholder
        return placeholder
    
    def load_sound(self, name: str) -> Optional[pygame.mixer.Sound]:
        """Load sound from file"""
        if name in self.sounds:
            return self.sounds[name]
        
        sound_path = os.path.join(self.asset_dir, 'sounds', f"{name}.wav")
        
        try:
            if os.path.exists(sound_path):
                sound = pygame.mixer.Sound(sound_path)
                self.sounds[name] = sound
                return sound
        except Exception as e:
            print(f"Error loading sound {name}: {e}")
        
        return None
    
    def load_texture_sheet(self, name: str, cols: int, rows: int, 
                          frame_width: int, frame_height: int) -> Dict[int, pygame.Surface]:
        """Load sprite sheet and split into frames"""
        cache_key = f"{name}_{cols}x{rows}"
        
        if cache_key in self.texture_sheets:
            return self.texture_sheets[cache_key]
        
        sheet_path = os.path.join(self.asset_dir, 'sheets', f"{name}.png")
        frames = {}
        
        try:
            if os.path.exists(sheet_path):
                sheet = pygame.image.load(sheet_path)
                frame_index = 0
                
                for row in range(rows):
                    for col in range(cols):
                        x = col * frame_width
                        y = row * frame_height
                        rect = pygame.Rect(x, y, frame_width, frame_height)
                        frame = sheet.subsurface(rect).copy()
                        frames[frame_index] = frame
                        frame_index += 1
                
                self.texture_sheets[cache_key] = frames
                return frames
        except Exception as e:
            print(f"Error loading texture sheet {name}: {e}")
        
        # Return placeholder frames
        return self._create_placeholder_frames(cols * rows, frame_width, frame_height)
    
    def _create_placeholder(self, name: str, size: Tuple[int, int] = None) -> pygame.Surface:
        """Create placeholder sprite"""
        if size is None:
            size = (64, 64)
        
        surface = pygame.Surface(size)
        surface.fill((200, 200, 200))
        
        # Add label
        label_map = {
            'dino': '🦖',
            'cactus': '🌵',
            'pteranodon': '🦅',
            'cloud': '☁️',
            'sun': '☀️'
        }
        
        label = label_map.get(name.split('_')[0], '?')
        font = pygame.font.Font(None, max(24, size[0] // 2))
        text = font.render(label, True, (100, 100, 100))
        rect = text.get_rect(center=(size[0]//2, size[1]//2))
        surface.blit(text, rect)
        
        return surface
    
    def _create_placeholder_frames(self, count: int, width: int, height: int) -> Dict[int, pygame.Surface]:
        """Create placeholder animation frames"""
        frames = {}
        for i in range(count):
            frame = pygame.Surface((width, height))
            frame.fill((200, 200, 200))
            font = pygame.font.Font(None, 20)
            text = font.render(str(i), True, (100, 100, 100))
            frame.blit(text, (5, 5))
            frames[i] = frame
        return frames
    
    def get_sprite(self, name: str, size: Tuple[int, int] = None) -> pygame.Surface:
        """Get sprite, loading if necessary"""
        return self.load_sprite(name, size)
    
    def get_sound(self, name: str) -> Optional[pygame.mixer.Sound]:
        """Get sound, loading if necessary"""
        return self.load_sound(name)
    
    def get_frame(self, sheet_name: str, frame_index: int, cols: int, rows: int,
                  frame_width: int, frame_height: int) -> pygame.Surface:
        """Get specific frame from texture sheet"""
        frames = self.load_texture_sheet(sheet_name, cols, rows, frame_width, frame_height)
        return frames.get(frame_index, self._create_placeholder((frame_width, frame_height)))
    
    def validate_assets(self) -> Dict[str, any]:
        """Validate all game assets"""
        required_assets = {
            'sprites': ['dino_idle', 'dino_jump', 'cactus_small', 'pteranodon'],
            'sounds': ['jump_sound', 'collision_sound', 'score_sound']
        }
        
        missing = []
        invalid = []
        
        for sprite in required_assets['sprites']:
            path = os.path.join(self.asset_dir, 'sprites', f"{sprite}.png")
            if not os.path.exists(path):
                missing.append(sprite)
            else:
                try:
                    pygame.image.load(path)
                except Exception:
                    invalid.append(sprite)
        
        for sound in required_assets['sounds']:
            path = os.path.join(self.asset_dir, 'sounds', f"{sound}.wav")
            if not os.path.exists(path):
                missing.append(sound)
            else:
                try:
                    pygame.mixer.Sound(path)
                except Exception:
                    invalid.append(sound)
        
        return {
            'all_valid': len(missing) == 0 and len(invalid) == 0,
            'missing': missing,
            'invalid': invalid,
            'total_assets': len(required_assets['sprites']) + len(required_assets['sounds'])
        }
    
    def preload_all(self) -> None:
        """Preload all common assets"""
        sprites = ['dino_idle', 'dino_jump', 'cactus_small', 'pteranodon']
        for sprite in sprites:
            self.load_sprite(sprite, (64, 64))
        
        sounds = ['jump_sound', 'collision_sound', 'score_sound']
        for sound in sounds:
            self.load_sound(sound)
    
    def clear_cache(self) -> None:
        """Clear sprite cache"""
        self.sprites.clear()
        self.texture_sheets.clear()
    
    def __repr__(self) -> str:
        return f"AssetManager(dir={self.asset_dir}, sprites={len(self.sprites)}, sounds={len(self.sounds)})"
