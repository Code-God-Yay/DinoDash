"""
═══════════════════════════════════════════════════════════════════════════════
UI MANAGER - ADVANCED USER INTERFACE & APP TILE SYSTEM
═══════════════════════════════════════════════════════════════════════════════

Comprehensive UI management system with advanced features including app tiles,
texture pack selector, animations, and accessibility support.

Features:
- App tile system for modern game mode selection
- Interactive game mode selector with visual tiles
- Texture pack browser with theme previews
- Button and text rendering with styling
- Score HUD display with real-time updates
- Menu, game over, pause, and tutorial screens
- Smooth animations and transitions
- Accessibility support (high contrast, screen reader)
- Performance-optimized rendering

Author: Dino Runner Development Team
Version: 2.0.0
License: MIT
═══════════════════════════════════════════════════════════════════════════════
"""

import pygame
import logging
from typing import Tuple, Callable, List, Optional, Dict, Any
from enum import Enum
from dataclasses import dataclass

from .constants import (
    FONT_SMALL,
    FONT_MEDIUM,
    FONT_LARGE,
    FONT_TINY,
    TILE_WIDTH,
    TILE_HEIGHT,
    TILE_BORDER_WIDTH,
    TILE_CORNER_RADIUS,
    COLOR_BACKGROUND,
    COLOR_TEXT,
)
from .texture_manager import get_texture_manager

# ═══════════════════════════════════════════════════════════════════════════
# LOGGING CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════════
# ENUMERATIONS & DATA CLASSES
# ═══════════════════════════════════════════════════════════════════════════

class ButtonState(Enum):
    """Button state enumeration"""
    NORMAL = 0
    HOVER = 1
    PRESSED = 2
    DISABLED = 3

class AnimationType(Enum):
    """Animation type enumeration"""
    FADE_IN = 'fade_in'
    FADE_OUT = 'fade_out'
    SLIDE_IN = 'slide_in'
    SLIDE_OUT = 'slide_out'
    PULSE = 'pulse'
    SCALE = 'scale'

@dataclass
class AnimationFrame:
    """Single animation frame"""
    duration: float  # milliseconds
    progress: float = 0.0
    finished: bool = False

# ═══════════════════════════════════════════════════════════════════════════
# BUTTON CLASS - ENHANCED INTERACTIVE ELEMENT
# ═══════════════════════════════════════════════════════════════════════════

class Button:
    """
    Advanced clickable button UI element with states, animations, and styling.
    
    Attributes:
        rect: Button rectangle
        text: Button label text
        callback: Function to call on click
        font: Pygame font for text rendering
        state: Current button state
    """
    
    def __init__(
        self,
        x: int,
        y: int,
        width: int,
        height: int,
        text: str,
        callback: Callable,
        font_size: int = FONT_SMALL,
        color_normal: Optional[Tuple[int, int, int]] = None,
        color_hover: Optional[Tuple[int, int, int]] = None,
        color_pressed: Optional[Tuple[int, int, int]] = None
    ):
        """
        Initialize button.
        
        Args:
            x: X position
            y: Y position
            width: Button width
            height: Button height
            text: Button text label
            callback: Function to call on click
            font_size: Font size in pixels
            color_normal: Normal state color (RGB)
            color_hover: Hover state color (RGB)
            color_pressed: Pressed state color (RGB)
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.callback = callback
        self.font = pygame.font.Font(None, font_size)
        self.state = ButtonState.NORMAL
        
        # Set default colors if not provided
        self.color_normal = color_normal or (0, 212, 255)
        self.color_hover = color_hover or (255, 107, 53)
        self.color_pressed = color_pressed or (255, 150, 100)
        self.color_disabled = (150, 150, 150)
        
        # Animation properties
        self.hover_scale = 1.0
        self.target_scale = 1.0
        self.animation_progress = 0.0
    
    def draw(self, surface: pygame.Surface) -> None:
        """
        Draw button to surface.
        
        Args:
            surface: Pygame surface to draw on
        """
        # Determine color based on state
        if self.state == ButtonState.DISABLED:
            color = self.color_disabled
        elif self.state == ButtonState.PRESSED:
            color = self.color_pressed
        elif self.state == ButtonState.HOVER:
            color = self.color_hover
        else:
            color = self.color_normal
        
        # Calculate scaled rectangle for animation
        scaled_rect = self.rect.copy()
        if self.hover_scale != 1.0:
            center = self.rect.center
            scaled_rect.width = int(self.rect.width * self.hover_scale)
            scaled_rect.height = int(self.rect.height * self.hover_scale)
            scaled_rect.center = center
        
        # Draw background with rounded corners
        pygame.draw.rect(
            surface,
            color,
            scaled_rect,
            border_radius=int(TILE_CORNER_RADIUS)
        )
        
        # Draw border
        pygame.draw.rect(
            surface,
            (255, 255, 255),
            scaled_rect,
            width=int(TILE_BORDER_WIDTH),
            border_radius=int(TILE_CORNER_RADIUS)
        )
        
        # Draw text centered
        text_surface = self.font.render(self.text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=scaled_rect.center)
        surface.blit(text_surface, text_rect)
    
    def update(self, mouse_pos: Tuple[int, int], mouse_pressed: bool) -> None:
        """
        Update button state based on mouse input.
        
        Args:
            mouse_pos: Current mouse position
            mouse_pressed: Whether mouse button is pressed
        """
        if self.state == ButtonState.DISABLED:
            self.target_scale = 1.0
            return
        
        is_hovered = self.rect.collidepoint(mouse_pos)
        
        if is_hovered:
            self.state = ButtonState.PRESSED if mouse_pressed else ButtonState.HOVER
            self.target_scale = 1.05  # Slight scale up on hover
        else:
            self.state = ButtonState.NORMAL
            self.target_scale = 1.0
        
        # Smooth scale animation
        self.hover_scale += (self.target_scale - self.hover_scale) * 0.1
    
    def handle_click(self, mouse_pos: Tuple[int, int]) -> bool:
        """
        Handle mouse click on button.
        
        Args:
            mouse_pos: Mouse position at click
        
        Returns:
            True if button was clicked
        """
        if self.rect.collidepoint(mouse_pos) and self.callback and self.state != ButtonState.DISABLED:
            self.callback()
            return True
        return False
    
    def disable(self) -> None:
        """Disable button (prevents interaction)"""
        self.state = ButtonState.DISABLED
    
    def enable(self) -> None:
        """Enable button"""
        if self.state == ButtonState.DISABLED:
            self.state = ButtonState.NORMAL

# ═══════════════════════════════════════════════════════════════════════════
# APP TILE CLASS - MODERN GAME MODE SELECTOR
# ═══════════════════════════════════════════════════════════════════════════

class AppTile:
    """
    Modern app tile for game mode selection.
    
    Displays game mode with icon, title, description, and difficulty indicator.
    Supports hover effects and smooth animations.
    """
    
    def __init__(
        self,
        x: int,
        y: int,
        mode_name: str,
        mode_id: str,
        description: str,
        icon_emoji: str,
        tile_color: Tuple[int, int, int],
        callback: Callable
    ):
        """
        Initialize app tile.
        
        Args:
            x: X position
            y: Y position
            mode_name: Display name of mode
            mode_id: Internal mode identifier
            description: Mode description text
            icon_emoji: Emoji icon for mode
            tile_color: Color of tile
            callback: Function to call when tile selected
        """
        self.rect = pygame.Rect(x, y, int(TILE_WIDTH), int(TILE_HEIGHT))
        self.mode_name = mode_name
        self.mode_id = mode_id
        self.description = description
        self.icon_emoji = icon_emoji
        self.tile_color = tile_color
        self.callback = callback
        
        # Animation properties
        self.is_hovered = False
        self.hover_progress = 0.0
        self.target_hover = 0.0
        self.rotation = 0.0
    
    def draw(self, surface: pygame.Surface) -> None:
        """
        Draw app tile to surface.
        
        Args:
            surface: Pygame surface to draw on
        """
        # Smooth hover animation
        self.hover_progress += (self.target_hover - self.hover_progress) * 0.15
        
        # Calculate shadow offset based on hover
        shadow_offset = int(5 * (1 - self.hover_progress))
        shadow_rect = self.rect.move(0, shadow_offset)
        
        # Draw shadow
        shadow_color = tuple(int(c * 0.3) for c in self.tile_color)
        pygame.draw.rect(
            surface,
            shadow_color,
            shadow_rect,
            border_radius=int(TILE_CORNER_RADIUS)
        )
        
        # Draw main tile with hover effect
        tile_color = tuple(
            int(c + (255 - c) * self.hover_progress * 0.2)
            for c in self.tile_color
        )
        pygame.draw.rect(
            surface,
            tile_color,
            self.rect,
            border_radius=int(TILE_CORNER_RADIUS)
        )
        
        # Draw border
        border_width = int(TILE_BORDER_WIDTH + self.hover_progress * 2)
        border_color = (255, 255, 255) if self.is_hovered else (200, 200, 200)
        pygame.draw.rect(
            surface,
            border_color,
            self.rect,
            width=border_width,
            border_radius=int(TILE_CORNER_RADIUS)
        )
        
        # Draw icon and text
        font_large = pygame.font.Font(None, FONT_MEDIUM)
        font_small = pygame.font.Font(None, FONT_TINY)
        
        # Icon
        icon_surface = font_large.render(self.icon_emoji, True, (255, 255, 255))
        icon_rect = icon_surface.get_rect(
            centerx=self.rect.centerx,
            top=self.rect.top + 10
        )
        surface.blit(icon_surface, icon_rect)
        
        # Mode name
        name_surface = font_small.render(self.mode_name, True, (255, 255, 255))
        name_rect = name_surface.get_rect(
            centerx=self.rect.centerx,
            top=self.rect.top + 45
        )
        surface.blit(name_surface, name_rect)
        
        # Description (truncated)
        truncated_desc = self.description[:30] + "..." if len(self.description) > 30 else self.description
        desc_surface = font_small.render(truncated_desc, True, (200, 200, 200))
        desc_rect = desc_surface.get_rect(
            centerx=self.rect.centerx,
            bottom=self.rect.bottom - 5
        )
        surface.blit(desc_surface, desc_rect)
    
    def update(self, mouse_pos: Tuple[int, int]) -> None:
        """
        Update tile state based on mouse position.
        
        Args:
            mouse_pos: Current mouse position
        """
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        self.target_hover = 1.0 if self.is_hovered else 0.0
    
    def handle_click(self, mouse_pos: Tuple[int, int]) -> bool:
        """
        Handle click on tile.
        
        Args:
            mouse_pos: Mouse position at click
        
        Returns:
            True if tile was clicked
        """
        if self.rect.collidepoint(mouse_pos) and self.callback:
            self.callback(self.mode_id)
            return True
        return False

# ═══════════════════════════════════════════════════════════════════════════
# ADVANCED UI MANAGER
# ═══════════════════════════════════════════════════════════════════════════

class UIManager:
    """
    Advanced UI manager with app tiles, animations, and accessibility.
    
    Manages all UI elements including buttons, tiles, text, and visual effects.
    """
    
    def __init__(self, screen_width: int, screen_height: int, game_modes: Dict[str, Any]):
        """
        Initialize UI manager.
        
        Args:
            screen_width: Screen width in pixels
            screen_height: Screen height in pixels
            game_modes: Dictionary of game modes (from constants.py)
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.game_modes = game_modes
        self.buttons: List[Button] = []
        self.tiles: List[AppTile] = []
        
        # Font setup
        self.font_large = pygame.font.Font(None, FONT_LARGE)
        self.font_medium = pygame.font.Font(None, FONT_MEDIUM)
        self.font_small = pygame.font.Font(None, FONT_SMALL)
        self.font_tiny = pygame.font.Font(None, FONT_TINY)
        
        # Texture manager for colors
        self.texture_manager = get_texture_manager()
        self.current_pack = self.texture_manager.current_pack
        
        logger.info(f"UI Manager initialized: {screen_width}x{screen_height}")
    
    def add_button(
        self,
        x: int,
        y: int,
        width: int,
        height: int,
        text: str,
        callback: Callable,
        font_size: int = 24
    ) -> Button:
        """
        Add button to UI.
        
        Args:
            x: X position
            y: Y position
            width: Width
            height: Height
            text: Button text
            callback: Click callback
            font_size: Font size
        
        Returns:
            Created Button object
        """
        button = Button(x, y, width, height, text, callback, font_size)
        self.buttons.append(button)
        return button
    
    def add_tile(
        self,
        x: int,
        y: int,
        mode_name: str,
        mode_id: str,
        description: str,
        icon_emoji: str,
        tile_color: Tuple[int, int, int],
        callback: Callable
    ) -> AppTile:
        """
        Add app tile to UI.
        
        Args:
            x: X position
            y: Y position
            mode_name: Mode display name
            mode_id: Mode identifier
            description: Mode description
            icon_emoji: Icon emoji
            tile_color: Tile color
            callback: Click callback
        
        Returns:
            Created AppTile object
        """
        tile = AppTile(
            x, y, mode_name, mode_id, description,
            icon_emoji, tile_color, callback
        )
        self.tiles.append(tile)
        return tile
    
    def draw_text(
        self,
        surface: pygame.Surface,
        text: str,
        size: str,
        color: Tuple[int, int, int],
        x: int,
        y: int
    ) -> None:
        """
        Draw text at position.
        
        Args:
            surface: Pygame surface
            text: Text to draw
            size: Font size ('large', 'medium', 'small', 'tiny')
            color: Text color (RGB)
            x: X position
            y: Y position
        """
        font_map = {
            'large': self.font_large,
            'medium': self.font_medium,
            'small': self.font_small,
            'tiny': self.font_tiny
        }
        font = font_map.get(size, self.font_small)
        text_surface = font.render(text, True, color)
        surface.blit(text_surface, (x, y))
    
    def draw_centered_text(
        self,
        surface: pygame.Surface,
        text: str,
        size: str,
        color: Tuple[int, int, int],
        y: int
    ) -> None:
        """
        Draw centered text.
        
        Args:
            surface: Pygame surface
            text: Text to draw
            size: Font size
            color: Text color
            y: Y position
        """
        font_map = {
            'large': self.font_large,
            'medium': self.font_medium,
            'small': self.font_small,
            'tiny': self.font_tiny
        }
        font = font_map.get(size, self.font_small)
        text_surface = font.render(text, True, color)
        x = (self.screen_width - text_surface.get_width()) // 2
        surface.blit(text_surface, (x, y))
    
    def draw_score_display(
        self,
        surface: pygame.Surface,
        score: int,
        mode: str,
        timer: int
    ) -> None:
        """
        Draw in-game HUD with score and timer.
        
        Args:
            surface: Pygame surface
            score: Current score
            mode: Game mode name
            timer: Elapsed time in milliseconds
        """
        # Score display
        score_text = f"Score: {score}"
        self.draw_text(surface, score_text, 'medium', (0, 212, 255), 20, 20)
        
        # Mode display with difficulty color
        mode_text = f"Mode: {mode.upper()}"
        mode_color = self._get_difficulty_color(mode)
        self.draw_text(surface, mode_text, 'small', mode_color, 20, 60)
        
        # Timer display
        seconds = timer // 1000
        timer_text = f"Time: {seconds}s"
        self.draw_text(surface, timer_text, 'medium', (255, 107, 53),
                      self.screen_width - 250, 20)
    
    def draw_menu_with_tiles(
        self,
        surface: pygame.Surface,
        game_modes: List[Dict[str, Any]]
    ) -> None:
        """
        Draw modern menu with app tiles.
        
        Args:
            surface: Pygame surface
            game_modes: List of game mode dictionaries
        """
        # Background gradient simulation
        surface.fill((245, 245, 245))
        
        # Title
        self.draw_centered_text(
            surface,
            "🦖 DINO RUNNER v2.0",
            'large',
            (10, 14, 39),
            50
        )
        
        # Subtitle
        self.draw_centered_text(
            surface,
            "Select Your Challenge",
            'medium',
            (100, 100, 100),
            130
        )
        
        # Draw all tiles
        for tile in self.tiles:
            tile.draw(surface)
        
        # Draw all buttons
        for button in self.buttons:
            button.draw(surface)
    
    def draw_gameover(
        self,
        surface: pygame.Surface,
        score: int,
        high_score: int,
        mode: str
    ) -> None:
        """
        Draw game over screen.
        
        Args:
            surface: Pygame surface
            score: Final score
            high_score: High score
            mode: Game mode played
        """
        # Semi-transparent overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))
        
        # Game Over text
        self.draw_centered_text(
            surface,
            "GAME OVER",
            'large',
            (255, 107, 53),
            100
        )
        
        # Score information
        score_color = (0, 212, 255)
        self.draw_centered_text(
            surface,
            f"Final Score: {score}",
            'medium',
            score_color,
            200
        )
        
        self.draw_centered_text(
            surface,
            f"High Score: {high_score}",
            'medium',
            score_color,
            250
        )
        
        # Mode display
        self.draw_centered_text(
            surface,
            f"Difficulty: {mode.upper()}",
            'small',
            (255, 255, 255),
            300
        )
    
    def draw_pause(self, surface: pygame.Surface) -> None:
        """
        Draw pause screen overlay.
        
        Args:
            surface: Pygame surface
        """
        # Semi-transparent overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(150)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))
        
        # Pause text
        self.draw_centered_text(
            surface,
            "PAUSED",
            'large',
            (0, 212, 255),
            250
        )
        
        # Instructions
        self.draw_centered_text(
            surface,
            "Press SPACE to resume",
            'small',
            (255, 255, 255),
            350
        )
    
    def draw_tutorial(self, surface: pygame.Surface) -> None:
        """
        Draw tutorial/instructions screen.
        
        Args:
            surface: Pygame surface
        """
        surface.fill((245, 245, 245))
        
        # Title
        self.draw_centered_text(
            surface,
            "HOW TO PLAY",
            'large',
            (10, 14, 39),
            40
        )
        
        # Instructions with emojis
        y = 120
        instructions = [
            "🦖 Use SPACE or UP ARROW to jump",
            "☁️ Avoid cacti 🌵 and pterodactyls 🦅",
            "⭐ Collect bonuses for extra points",
            "📈 Reach high scores on the leaderboard",
            "🎮 Try different difficulty modes",
            "🌙 Enable Dark mode for night gaming",
            "♿ Use accessibility options if needed",
            "",
            "Press SPACE to start playing!"
        ]
        
        for instruction in instructions:
            self.draw_centered_text(
                surface,
                instruction,
                'small',
                (100, 100, 100),
                y
            )
            y += 45

    def draw_leaderboard_screen(self, surface: pygame.Surface, scores: List[Dict[str, Any]]) -> None:
        """
        Draw leaderboard screen.
        
        Args:
            surface: Pygame surface
            scores: List of dictionaries with 'player' and 'score'
        """
        surface.fill(COLOR_BACKGROUND)

        self.draw_centered_text(surface, "LEADERBOARD", 'large', COLOR_TEXT, 50)

        if not scores:
            self.draw_centered_text(surface, "No scores yet!", 'medium', COLOR_TEXT, 150)
        else:
            y_offset = 150
            for i, score_entry in enumerate(scores):
                player_name = score_entry.get("player", "Unknown")
                score_value = score_entry.get("score", 0)
                self.draw_centered_text(surface, f"{i+1}. {player_name}: {score_value}", 'small', COLOR_TEXT, y_offset)
                y_offset += 40
        self.draw_centered_text(surface, "Click anywhere to return to the menu.", 'small', COLOR_TEXT, y_offset + 50)

    
    def draw_texture_pack_selector(self, surface: pygame.Surface) -> None:
        """
        Draw texture pack selection screen.
        
        Args:
            surface: Pygame surface
        """
        surface.fill((245, 245, 245))
        
        # Title
        self.draw_centered_text(
            surface,
            "🎨 TEXTURE PACKS",
            'large',
            (10, 14, 39),
            40
        )
        
        # Available packs
        packs = self.texture_manager.get_available_packs()
        y = 150
        for pack_id in packs:
            pack_info = self.texture_manager.get_pack_info(pack_id)
            if pack_info:
                current_pack_id = self.texture_manager.current_pack.pack_id if self.texture_manager.current_pack else None
                status = "✓" if pack_id == current_pack_id else " "
                text = f"{status} {pack_info['name']} - {pack_info['description']}"
                self.draw_centered_text(
                    surface,
                    text,
                    'small',
                    (100, 100, 100),
                    y
                )
                y += 40
    
    def update(self, mouse_pos: Tuple[int, int], mouse_pressed: bool) -> None:
        """
        Update all UI elements.
        
        Args:
            mouse_pos: Current mouse position
            mouse_pressed: Whether mouse is pressed
        """
        # Update buttons
        for button in self.buttons:
            button.update(mouse_pos, mouse_pressed)
        
        # Update tiles
        for tile in self.tiles:
            tile.update(mouse_pos)
    
    def handle_click(self, mouse_pos: Tuple[int, int]) -> bool:
        """
        Handle mouse click on UI elements.
        
        Args:
            mouse_pos: Click position
        
        Returns:
            True if any element was clicked
        """
        # Check tiles first (higher priority)
        for tile in self.tiles:
            if tile.handle_click(mouse_pos):
                return True
        
        # Check buttons
        for button in self.buttons:
            if button.handle_click(mouse_pos):
                return True
        
        return False
    
    def clear(self) -> None:
        """Clear all UI elements"""
        self.buttons.clear()
        self.tiles.clear()
    
    def _get_difficulty_color(self, mode: str) -> Tuple[int, int, int]:
        """
        Get color for difficulty mode.
        
        Args:
            mode: Mode name (easy, normal, hard, expert, endless)
        
        Returns:
            RGB color tuple
        """
        colors = {
            'easy': (100, 200, 100),
            'normal': (0, 212, 255),
            'hard': (255, 150, 0),
            'expert': (255, 0, 100),
            'endless': (255, 107, 53)
        }
        return colors.get(mode.lower(), (255, 255, 255))
    
    def __repr__(self) -> str:
        """String representation"""
        return (f"UIManager(buttons={len(self.buttons)}, tiles={len(self.tiles)}, "
                f"screen={self.screen_width}x{self.screen_height})")
