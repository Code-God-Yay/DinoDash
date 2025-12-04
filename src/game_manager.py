# ============================================
# Game Manager - Dino Runner v2.0
# ============================================

import pygame
import random
import time
import math
import requests
import json
from typing import Tuple, List, Dict, Optional
from dataclasses import dataclass
from enum import Enum

from .constants import *
from .config import ConfigManager
from .asset_manager import AssetManager
from .ui_manager import UIManager

@dataclass
class GameObject:
    """Base game object"""
    x: float
    y: float
    width: int
    height: int
    
    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Dino(GameObject):
    """Player character"""
    
    def __init__(self, x: float, y: float, asset_manager: AssetManager):
        super().__init__(x, y, DINO_WIDTH, DINO_HEIGHT)
        self.velocity_y = 0
        self.is_jumping = False
        self.asset_manager = asset_manager
    
    def jump(self, gravity: float) -> None:
        """Start jump"""
        if not self.is_jumping:
            self.velocity_y = JUMP_POWER
            self.is_jumping = True
    
    def update(self, gravity: float) -> None:
        """Update physics"""
        if self.is_jumping:
            self.velocity_y += gravity
            self.y += self.velocity_y
            
            # Check ground collision
            if self.y >= GROUND_Y - self.height:
                self.y = GROUND_Y - self.height
                self.velocity_y = 0
                self.is_jumping = False
    
    def draw(self, surface: pygame.Surface) -> None:
        """Draw dino"""
        sprite = self.asset_manager.load_sprite('dino_idle', (self.width, self.height))
        surface.blit(sprite, (self.x, self.y))

class Obstacle(GameObject):
    """Base obstacle class"""
    
    def __init__(self, x: float, y: float, width: int, height: int, speed: float):
        super().__init__(x, y, width, height, speed)
        self.speed = speed
    
    def update(self) -> None:
        """Move obstacle"""
        self.x -= self.speed
    
    def is_offscreen(self) -> bool:
        """Check if obstacle is off-screen"""
        return self.x + self.width < 0
    
    def draw(self, surface: pygame.Surface) -> None:
        """Draw obstacle"""
        pygame.draw.rect(surface, (100, 50, 50), self.rect)

class Cactus(Obstacle):
    """Cactus obstacle"""
    
    def __init__(self, x: float, speed: float, asset_manager: AssetManager):
        super().__init__(x, GROUND_Y - CACTUS_HEIGHT, CACTUS_WIDTH, CACTUS_HEIGHT, speed)
        self.asset_manager = asset_manager
    
    def draw(self, surface: pygame.Surface) -> None:
        """Draw cactus"""
        sprite = self.asset_manager.load_sprite('cactus_small', (self.width, self.height))
        surface.blit(sprite, (self.x, self.y))

class Pteranodon(Obstacle):
    """Flying pteranodon obstacle"""
    
    def __init__(self, x: float, speed: float, asset_manager: AssetManager):
        super().__init__(x, 250, PTERANODON_WIDTH, PTERANODON_HEIGHT, speed)
        self.asset_manager = asset_manager
        self.bob_offset = 0
        self.bob_direction = 1
    
    def update(self) -> None:
        """Update pteranodon with bobbing motion"""
        super().update()
        
        # Bobbing motion
        self.bob_offset += PTERANODON_BOB_SPEED * self.bob_direction
        if abs(self.bob_offset) > 20:
            self.bob_direction *= -1
        
        self.y = 250 + self.bob_offset
    
    def draw(self, surface: pygame.Surface) -> None:
        """Draw pteranodon"""
        sprite = self.asset_manager.load_sprite('pteranodon', (self.width, self.height))
        surface.blit(sprite, (self.x, self.y))

class GameManager:
    """Main game manager"""
    
    def __init__(self, screen_width: int, screen_height: int):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.state = STATE_MENU
        self.clock = pygame.time.Clock()
        
        # Managers
        self.config = ConfigManager('config.json')
        self.asset_manager = AssetManager('assets')
        self.ui_manager = UIManager(screen_width, screen_height)
        
        # Game objects
        self.dino = Dino(DINO_START_X, DINO_START_Y, self.asset_manager)
        self.obstacles: List[Obstacle] = []
        
        # Game state
        self.score = 0
        self.high_score = self._load_high_score()
        self.game_mode = self.config.get('difficulty.current_mode', DEFAULT_MODE)
        self.mode_config = self.config.get_game_mode_config()
        self.game_time = 0
        self.last_spawn_time = 0
        self.last_score_time = 0
        
        # Physics
        self.gravity = self.config.get('physics.gravity', GRAVITY)
        self.game_speed = 8.0 * self.mode_config['speed']
        self.spawn_interval = self.mode_config['spawn_interval']
        self.sun_x = 0
        self.sun_speed = self.mode_config['sun_speed']  # CRITICAL FIX: Proper sun speed
        
        # Setup menu
        self._setup_menu()
    
    def _setup_menu(self) -> None:
        """Setup main menu buttons"""
        self.ui_manager.clear_buttons()
        
        button_y = 200
        for mode in GAME_MODES.keys():
            self.ui_manager.add_.button(
                (self.screen_width - 300) // 2,
                button_y,
                300,
                60,
                f"Play {GAME_MODES[mode]['name']}",
                lambda m=mode: self.start_game(m),
                font_size=24
            )
            button_y += 80
    
    def start_game(self, mode: str) -> None:
        """Start game with selected difficulty"""
        self.config.set_game_mode(mode)
        self.game_mode = mode
        self.mode_config = self.config.get_game_mode_config()
        
        # Reset game state
        self.score = 0
        self.game_time = 0
        self.last_spawn_time = 0
        self.last_score_time = 0
        self.obstacles.clear()
        
        # Update game parameters
        self.game_speed = 8.0 * self.mode_config['speed']
        self.spawn_interval = self.mode_config['spawn_interval']
        self.sun_speed = self.mode_config['sun_speed']  # CRITICAL: Apply sun speed from mode config
        
        # Reset player
        self.dino = Dino(DINO_START_X, DINO_START_Y, self.asset_manager)
        
        # Transition to playing state
        self.state = STATE_PLAYING
    
    def update(self, dt: float, keys: List[bool], mouse_pos: Tuple[int, int], 
               mouse_pressed: bool) -> None:
        """Update game state"""
        self.ui_manager.update(mouse_pos, mouse_pressed)
        
        if self.state == STATE_MENU:
            self._update_menu(mouse_pos, mouse_pressed)
        
        elif self.state == STATE_PLAYING:
            self._update_playing(dt, keys)
        
        elif self.state == STATE_GAMEOVER:
            self._update_gameover(mouse_pos, mouse_pressed)
    
    def _update_menu(self, mouse_pos: Tuple[int, int], mouse_pressed: bool) -> None:
        """Update menu state"""
        if mouse_pressed:
            self.ui_manager.handle_click(mouse_pos)
    
    def _update_playing(self, dt: float, keys: List[bool]) -> None:
        """Update playing state"""
        # Handle input
        if keys[pygame.K_SPACE] or keys[pygame.K_UP]:
            self.dino.jump(self.gravity)
        
        if keys[pygame.K_p]:
            self.state = STATE_PAUSED
        
        # Update game objects
        self.dino.update(self.gravity)
        
        for obstacle in self.obstacles[:]:
            obstacle.update()
            if obstacle.is_offscreen():
                self.obstacles.remove(obstacle)
        
        # Spawn obstacles
        self.game_time += dt
        if self.game_time - self.last_spawn_time > self.spawn_interval:
            self._spawn_obstacle()
            self.last_spawn_time = self.game_time
        
        # Update score
        if self.game_time - self.last_score_time > SCORE_INCREMENT_INTERVAL:
            self.score += int(self.mode_config['score_multiplier'] * 10)
            self.last_score_time = self.game_time
        
        # Update sun position (with correct speed from mode config)
        self.sun_x += self.sun_speed * self.game_speed
        if self.sun_x > self.screen_width:
            self.sun_x = 0
        
        # Collision detection
        for obstacle in self.obstacles:
            if self._check_collision(self.dino, obstacle):
                self._handle_game_over()
    
    def _handle_game_over(self):
        """Handle game over state"""
        self.state = STATE_GAMEOVER
        self.save_high_score()
        self._submit_score_to_leaderboard()

    def _submit_score_to_leaderboard(self):
        """Submit score to the leaderboard server"""
        player_name = "DinoPlayer"
        score_data = {"player": player_name, "score": self.score}
        try:
            response = requests.post("http://localhost:8001/submit-score", json=score_data, timeout=5)
            if response.status_code == 200:
                print("Score submitted successfully")
            else:
                print(f"Failed to submit score: {response.status_code} - {response.text}")
        except requests.exceptions.RequestException as e:
            print(f"Error connecting to leaderboard server: {e}")

    def _update_gameover(self, mouse_pos: Tuple[int, int], mouse_pressed: bool) -> None:
        """Update game over state"""
        if mouse_pressed:
            self.state = STATE_MENU
            self._setup_menu()
    
    def _spawn_obstacle(self) -> None:
        """Spawn random obstacle"""
        x = self.screen_width
        
        # In endless mode, increase difficulty over time
        speed_multiplier = 1.0
        if self.game_mode == 'endless':
            speed_multiplier = 1.0 + (self.game_time / 60000)  # Increases every minute
        
        spawn_speed = self.game_speed * speed_multiplier
        
        # Random obstacle type
        if random.random() < self.mode_config['obstacle_frequency']:
            if random.random() < 0.6:
                self.obstacles.append(Cactus(x, spawn_speed, self.asset_manager))
            else:
                self.obstacles.append(Pteranodon(x, spawn_speed, self.asset_manager))
    
    def _check_collision(self, dino: Dino, obstacle: Obstacle) -> bool:
        """Check collision between dino and obstacle"""
        return dino.rect.colliderect(obstacle.rect)
    
    def draw(self, surface: pygame.Surface) -> None:
        """Draw game"""
        if self.state == STATE_MENU:
            self._draw_menu(surface)
        elif self.state == STATE_PLAYING:
            self._draw_playing(surface)
        elif self.state == STATE_PAUSED:
            self._draw_paused(surface)
        elif self.state == STATE_GAMEOVER:
            self._draw_gameover(surface)
    
    def _draw_menu(self, surface: pygame.Surface) -> None:
        """Draw menu"""
        self.ui_manager.draw_menu(surface, list(GAME_MODES.keys()))
    
    def _draw_playing(self, surface: pygame.Surface) -> None:
        """Draw playing state"""
        # Background
        surface.fill(COLOR_BACKGROUND)
        
        # Sun
        self._draw_sun(surface)
        
        # Clouds
        self._draw_clouds(surface)
        
        # Ground
        self._draw_ground(surface)
        
        # Game objects
        self.dino.draw(surface)
        for obstacle in self.obstacles:
            obstacle.draw(surface)
        
        # HUD
        self.ui_manager.draw_score_display(surface, self.score, self.game_mode, int(self.game_time))
    
    def _draw_paused(self, surface: pygame.Surface) -> None:
        """Draw paused overlay"""
        self._draw_playing(surface)
        self.ui_manager.draw_pause(surface)
    
    def _draw_gameover(self, surface: pygame.Surface) -> None:
        """Draw game over screen"""
        self._draw_playing(surface)
        self.ui_manager.draw_gameover(surface, self.score, self.high_score, self.game_mode)
    
    def _draw_ground(self, surface: pygame.Surface) -> None:
        """Draw ground"""
        pygame.draw.line(surface, COLOR_GROUND, (0, GROUND_Y), 
                        (self.screen_width, GROUND_Y), 3)
        
        # Draw ground grid
        for x in range(0, self.screen_width, 50):
            pygame.draw.line(surface, (200, 200, 200), (x, GROUND_Y), 
                           (x, GROUND_Y + 10))
    
    def _draw_sun(self, surface: pygame.Surface) -> None:
        """Draw sun with correct speed"""
        sun_y = 60
        pygame.draw.circle(surface, (255, 200, 0), (int(self.sun_x), sun_y), 30)
        # Rays
        for angle in range(0, 360, 30):
            rad = math.radians(angle)
            x = int(self.sun_x + 50 * math.cos(rad))
            y = int(sun_y + 50 * math.sin(rad))
            pygame.draw.line(surface, (255, 200, 0), 
                           (int(self.sun_x), sun_y), (x, y), 2)
    
    def _draw_clouds(self, surface: pygame.Surface) -> None:
        """Draw decorative clouds"""
        # Cloud 1
        pygame.draw.circle(surface, (200, 200, 200), (200, 100), 30)
        pygame.draw.circle(surface, (200, 200, 200), (230, 95), 25)
        pygame.draw.circle(surface, (200, 200, 200), (170, 95), 25)
        
        # Cloud 2
        pygame.draw.circle(surface, (180, 180, 180), (800, 80), 35)
        pygame.draw.circle(surface, (180, 180, 180), (840, 70), 30)
        pygame.draw.circle(surface, (180, 180, 180), (760, 70), 30)
    
    def set_game_mode(self, mode: str) -> bool:
        """Set game mode"""
        return self.config.set_game_mode(mode)
    
    def _load_high_score(self) -> int:
        """Load high score from file"""
        try:
            with open('highscore.txt', 'r') as f:
                return int(f.read().strip())
        except:
            return 0
    
    def save_high_score(self) -> None:
        """Save high score to file"""
        if self.score > self.high_score:
            self.high_score = self.score
            with open('highscore.txt', 'w') as f:
                f.write(str(self.high_score))
    
    def __repr__(self) -> str:
        return f"GameManager(mode={self.game_mode}, score={self.score}, state={self.state})"
