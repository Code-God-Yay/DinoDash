# ============================================
# UI Manager - Dino Runner v2.0
# ============================================

import pygame
from typing import Tuple, Callable, List, Optional
from enum import Enum

class ButtonState(Enum):
    NORMAL = 0
    HOVER = 1
    PRESSED = 2

class Button:
    """Clickable button UI element"""
    
    def __init__(self, x: int, y: int, width: int, height: int, text: str, 
                 callback: Callable, font_size: int = 24):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.callback = callback
        self.font = pygame.font.Font(None, font_size)
        self.state = ButtonState.NORMAL
        self.color_normal = (0, 212, 255)
        self.color_hover = (255, 107, 53)
        self.color_pressed = (255, 150, 100)
    
    def draw(self, surface: pygame.Surface) -> None:
        """Draw button"""
        color = self.color_normal
        if self.state == ButtonState.HOVER:
            color = self.color_hover
        elif self.state == ButtonState.PRESSED:
            color = self.color_pressed
        
        # Draw background
        pygame.draw.rect(surface, color, self.rect, border_radius=5)
        pygame.draw.rect(surface, (255, 255, 255), self.rect, 2, border_radius=5)
        
        # Draw text
        text_surface = self.font.render(self.text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)
    
    def update(self, mouse_pos: Tuple[int, int], mouse_pressed: bool) -> None:
        """Update button state"""
        if self.rect.collidepoint(mouse_pos):
            self.state = ButtonState.PRESSED if mouse_pressed else ButtonState.HOVER
        else:
            self.state = ButtonState.NORMAL
    
    def handle_click(self, mouse_pos: Tuple[int, int]) -> None:
        """Handle button click"""
        if self.rect.collidepoint(mouse_pos) and self.callback:
            self.callback()

class UIManager:
    """Manages UI elements"""
    
    def __init__(self, screen_width: int, screen_height: int):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.buttons = []
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 24)
        self.font_tiny = pygame.font.Font(None, 16)
    
    def add_button(self, x: int, y: int, width: int, height: int, text: str,
                   callback: Callable, font_size: int = 24) -> Button:
        """Add button to UI"""
        button = Button(x, y, width, height, text, callback, font_size)
        self.buttons.append(button)
        return button
    
    def draw_text(self, surface: pygame.Surface, text: str, size: str,
                  color: Tuple[int, int, int], x: int, y: int) -> None:
        """Draw text on surface"""
        font_map = {
            'large': self.font_large,
            'medium': self.font_medium,
            'small': self.font_small,
            'tiny': self.font_tiny
        }
        font = font_map.get(size, self.font_small)
        text_surface = font.render(text, True, color)
        surface.blit(text_surface, (x, y))
    
    def draw_centered_text(self, surface: pygame.Surface, text: str, size: str,
                           color: Tuple[int, int, int], y: int) -> None:
        """Draw centered text"""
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
    
    def draw_score_display(self, surface: pygame.Surface, score: int, 
                          mode: str, timer: int) -> None:
        """Draw HUD score display"""
        # Score
        score_text = f"Score: {score}"
        self.draw_text(surface, score_text, 'medium', (0, 212, 255), 20, 20)
        
        # Mode
        mode_text = f"Mode: {mode.upper()}"
        mode_color = self._get_difficulty_color(mode)
        self.draw_text(surface, mode_text, 'small', mode_color, 20, 60)
        
        # Timer
        seconds = timer // 1000
        timer_text = f"Time: {seconds}s"
        self.draw_text(surface, timer_text, 'medium', (255, 107, 53), 
                      self.screen_width - 250, 20)
    
    def draw_menu(self, surface: pygame.Surface, game_modes: List[str]) -> None:
        """Draw main menu"""
        # Background
        surface.fill((245, 245, 245))
        
        # Title
        self.draw_centered_text(surface, "🦖 DINO RUNNER v2.0", 'large', 
                               (10, 14, 39), 50)
        
        # Subtitle
        self.draw_centered_text(surface, "Select Difficulty", 'medium', 
                               (100, 100, 100), 150)
        
        # Draw all buttons
        for button in self.buttons:
            button.draw(surface)
    
    def draw_gameover(self, surface: pygame.Surface, score: int, 
                     high_score: int, mode: str) -> None:
        """Draw game over screen"""
        # Semi-transparent overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))
        
        # Game Over text
        self.draw_centered_text(surface, "GAME OVER", 'large', 
                               (255, 107, 53), 100)
        
        # Score info
        score_color = (0, 212, 255)
        self.draw_centered_text(surface, f"Final Score: {score}", 'medium', 
                               score_color, 200)
        self.draw_centered_text(surface, f"High Score: {high_score}", 'medium', 
                               score_color, 250)
        self.draw_centered_text(surface, f"Difficulty: {mode.upper()}", 'small', 
                               (255, 255, 255), 300)
    
    def draw_pause(self, surface: pygame.Surface) -> None:
        """Draw pause overlay"""
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(150)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))
        
        self.draw_centered_text(surface, "PAUSED", 'large', 
                               (0, 212, 255), 250)
        self.draw_centered_text(surface, "Press SPACE to resume", 'small', 
                               (255, 255, 255), 350)
    
    def draw_tutorial(self, surface: pygame.Surface) -> None:
        """Draw tutorial screen"""
        surface.fill((245, 245, 245))
        
        # Title
        self.draw_centered_text(surface, "HOW TO PLAY", 'large', 
                               (10, 14, 39), 40)
        
        # Instructions
        y = 120
        instructions = [
            "🦖 Use SPACE or UP ARROW to jump",
            "☁️ Avoid cacti 🌵 and pterodactyls 🦅",
            "⭐ Collect bonuses for points",
            "📈 Reach high scores on the leaderboard",
            "🎮 Try different difficulty modes",
            "",
            "Press SPACE to start playing!"
        ]
        
        for instruction in instructions:
            self.draw_centered_text(surface, instruction, 'small', 
                                   (100, 100, 100), y)
            y += 50
    
    def update(self, mouse_pos: Tuple[int, int], mouse_pressed: bool) -> None:
        """Update UI state"""
        for button in self.buttons:
            button.update(mouse_pos, mouse_pressed)
    
    def handle_click(self, mouse_pos: Tuple[int, int]) -> None:
        """Handle mouse click"""
        for button in self.buttons:
            button.handle_click(mouse_pos)
    
    def clear_buttons(self) -> None:
        """Clear all buttons"""
        self.buttons.clear()
    
    def _get_difficulty_color(self, mode: str) -> Tuple[int, int, int]:
        """Get color for difficulty mode"""
        colors = {
            'easy': (100, 200, 100),
            'normal': (0, 212, 255),
            'hard': (255, 150, 0),
            'expert': (255, 0, 100),
            'endless': (255, 107, 53)
        }
        return colors.get(mode, (255, 255, 255))
    
    def __repr__(self) -> str:
        return f"UIManager(buttons={len(self.buttons)})"
