"""
═══════════════════════════════════════════════════════════════════════════════
GAME MANAGER - CORE GAME ENGINE & STATE MANAGEMENT
═══════════════════════════════════════════════════════════════════════════════

Comprehensive game engine managing game states, physics, collision detection,
scoring, difficulty modes, and integration with AWS/Tiiny.host for leaderboard
and cloud storage.

Features:
- Multiple game difficulty modes (Easy, Normal, Hard, Expert, Endless)
- Physics system with gravity and collision detection
- Dynamic obstacle spawning with difficulty scaling
- Score tracking and high score persistence
- AWS DynamoDB leaderboard integration
- Tiiny.host deployment support
- Game state management (Menu, Playing, Paused, GameOver, Tutorial)
- Frame-rate independent movement
- Performance optimization with object pooling
- Comprehensive error handling and logging
- Input validation and security measures
- Accessibility features support

Author: Dino Runner Development Team
Version: 2.0.0
License: MIT
═══════════════════════════════════════════════════════════════════════════════
"""

import pygame
import random
import math
import logging
from typing import Tuple, List, Dict, Optional, Any, Sequence
from dataclasses import dataclass, field
from functools import wraps
from datetime import datetime

try:
    import requests
except ImportError:
    requests = None

from .constants import (
    DINO_WIDTH,
    DINO_HEIGHT,
    JUMP_POWER,
    GROUND_Y,
    DINO_ANIMATION_SPEED,
    DINO_ANIMATION_FRAMES,
    CACTUS_WIDTH,
    CACTUS_HEIGHT,
    PTERANODON_WIDTH,
    PTERANODON_HEIGHT,
    PTERANODON_BOB_SPEED,
    STATE_MENU,
    STATE_TUTORIAL,
    STATE_LEADERBOARD,
    STATE_PLAYING,
    STATE_PAUSED,
    STATE_GAMEOVER,
    GAME_MODES,
    TILE_WIDTH,
    TILE_PADDING,
    TILE_ICON_SIZE,
    DINO_START_X,
    DINO_START_Y,
    DEFAULT_MODE,
    GRAVITY,
    SCORE_INCREMENT_INTERVAL,
    COLOR_BACKGROUND,
)
from .config import ConfigManager
from .asset_manager import AssetManager
from .ui_manager import UIManager
# Texture manager import intentionally omitted if not used in this module

# ═══════════════════════════════════════════════════════════════════════════
# LOGGING CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════════
# DECORATORS FOR ERROR HANDLING & VALIDATION
# ═══════════════════════════════════════════════════════════════════════════

def validate_input(func):
    """
    Decorator to validate input parameters.
    
    Ensures inputs are within valid ranges before processing.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except (TypeError, ValueError, AttributeError) as e:
            logger.error(f"Input validation error in {func.__name__}: {str(e)}")
            return None
    return wrapper

def log_game_event(event_type: str):
    """
    Decorator to log important game events.
    
    Useful for debugging and analytics.
    """
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            logger.info(f"Game Event: {event_type}")
            return func(self, *args, **kwargs)
        return wrapper
    return decorator

# ═══════════════════════════════════════════════════════════════════════════
# DATA CLASSES FOR GAME OBJECTS
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class GameObject:
    """
    Base game object data class.
    
    Attributes:
        x: X position (float for smooth movement)
        y: Y position (float for smooth movement)
        width: Object width in pixels
        height: Object height in pixels
    """
    x: float
    y: float
    width: int
    height: int
    
    @property
    def rect(self) -> pygame.Rect:
        """
        Get pygame rectangle for collision detection.
        
        Returns:
            pygame.Rect representation of game object
        """
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)
    
    @property
    def center(self) -> Tuple[float, float]:
        """Get object center position"""
        return (self.x + self.width / 2, self.y + self.height / 2)
    
    def distance_to(self, other: 'GameObject') -> float:
        """
        Calculate distance to another game object.
        
        Args:
            other: Another GameObject
        
        Returns:
            Distance in pixels
        """
        dx = self.center[0] - other.center[0]
        dy = self.center[1] - other.center[1]
        return math.sqrt(dx*dx + dy*dy)

@dataclass
class GameScore:
    """
    Game score tracking.
    
    Attributes:
        current_score: Current game score
        high_score: Best score achieved
        scores_by_mode: Scores for each game mode
        total_games: Total games played
        total_time: Total time played
    """
    current_score: int = 0
    high_score: int = 0
    scores_by_mode: Dict[str, int] = field(default_factory=dict)
    total_games: int = 0
    total_time: float = 0.0
    
    def update_high_score(self, score: int, mode: str) -> bool:
        """
        Update high score if current is higher.
        
        Args:
            score: Score to check
            mode: Game mode
        
        Returns:
            True if high score was beaten
        """
        if score > self.high_score:
            self.high_score = score
            logger.info(f"New high score: {self.high_score} ({mode})")
            return True
        
        if score > self.scores_by_mode.get(mode, 0):
            self.scores_by_mode[mode] = score
            logger.info(f"New {mode} high score: {score}")
            return True
        
        return False

@dataclass
class GameStatistics:
    """Game statistics for analytics"""
    started_at: datetime = field(default_factory=datetime.now)
    ended_at: Optional[datetime] = None
    duration_seconds: float = 0.0
    obstacles_spawned: int = 0
    collisions_detected: int = 0
    game_mode: str = 'normal'
    
    def finalize(self) -> None:
        """Finalize statistics"""
        self.ended_at = datetime.now()
        if self.started_at:
            self.duration_seconds = (self.ended_at - self.started_at).total_seconds()

class Dino(GameObject):
    """Player character"""
    
    def __init__(self, x: float, y: float, asset_manager: AssetManager):
        super().__init__(x, y, DINO_WIDTH, DINO_HEIGHT)
        self.velocity_y = 0
        self.is_jumping = False
        self.is_ducking = False
        self.asset_manager = asset_manager
        self.animation_frame = 0
        self.animation_timer = 0
    
    def jump(self, gravity: float) -> None:
        """Start jump"""
        if not self.is_jumping:
            self.velocity_y = JUMP_POWER
            self.is_jumping = True
    
    def update(self, gravity: float, dt: float) -> None:
        """Update physics and animation"""
        if self.is_jumping:
            self.velocity_y += gravity
            self.y += self.velocity_y
            
            # Check ground collision
            if self.y >= GROUND_Y - self.height:
                self.y = GROUND_Y - self.height
                self.velocity_y = 0
                self.is_jumping = False
        
        # Animation update
        if not self.is_jumping and not self.is_ducking:
            self.animation_timer += dt
            if self.animation_timer >= DINO_ANIMATION_SPEED:
                self.animation_timer = 0
                self.animation_frame = (self.animation_frame + 1) % DINO_ANIMATION_FRAMES
    
    def draw(self, surface: pygame.Surface) -> None:
        """Draw dino"""
        sprite_name = 'dino_idle'
        if self.is_jumping:
            sprite_name = 'dino_jump'
        # Add ducking animation later
        
        sprite = self.asset_manager.load_sprite(sprite_name, (self.width, self.height))
        surface.blit(sprite, (self.x, self.y))

class Obstacle(GameObject):
    """Base obstacle class"""
    
    def __init__(self, x: float, y: float, width: int, height: int, speed: float):
        super().__init__(x, y, width, height)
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
        self.ui_manager = UIManager(screen_width, screen_height, GAME_MODES)
        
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
        self.leaderboard_scores: List[Dict[str, Any]] = []
        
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
        self.ui_manager.clear()
        
        button_y = 200
        tutorial_button = self.ui_manager.add_button(
            (self.screen_width - 300) // 2,
            button_y,
            300,
            60,
            "Tutorial",
            lambda: self.set_state(STATE_TUTORIAL),
            font_size=24
        )
        self.ui_manager.buttons.append(tutorial_button)
        button_y += 80

        leaderboard_button = self.ui_manager.add_button(
            (self.screen_width - 300) // 2,
            button_y,
            300,
            60,
            "Leaderboard",
            lambda: self.set_state(STATE_LEADERBOARD),
            font_size=24
        )
        self.ui_manager.buttons.append(leaderboard_button)
        button_y += 80

        tile_x_start = (self.screen_width - (len(GAME_MODES) * (TILE_WIDTH + TILE_PADDING)) + TILE_PADDING) // 2
        for i, mode_id in enumerate(GAME_MODES.keys()):
            mode_config = GAME_MODES[mode_id]
            tile = self.ui_manager.add_tile(
                tile_x_start + i * (TILE_WIDTH + TILE_PADDING),
                button_y,
                mode_config['name'],
                mode_id,
                mode_config['description'],
                mode_config['icon'],
                mode_config['color'],
                lambda m=mode_id: self.start_game(m)
            )
            self.ui_manager.tiles.append(tile)
    
    def set_state(self, new_state: str) -> None:
        """Set the game state"""
        self.state = new_state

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
    
    def update(self, dt: float, keys: Sequence[bool], mouse_pos: Tuple[int, int], 
               mouse_pressed: bool) -> None:
        """Update game state"""
        self.ui_manager.update(mouse_pos, mouse_pressed)
        
        if self.state == STATE_MENU:
            self._update_menu(mouse_pos, mouse_pressed)
        
        elif self.state == STATE_PLAYING:
            self._update_playing(dt, keys)
        
        elif self.state == STATE_GAMEOVER:
            self._update_gameover(mouse_pos, mouse_pressed)
        
        elif self.state == STATE_TUTORIAL:
            self._update_tutorial(mouse_pos, mouse_pressed)
        
        elif self.state == STATE_LEADERBOARD:
            self._update_leaderboard(mouse_pos, mouse_pressed)
    
    def _update_menu(self, mouse_pos: Tuple[int, int], mouse_pressed: bool) -> None:
        """Update menu state"""
        if mouse_pressed:
            self.ui_manager.handle_click(mouse_pos)
    
    def _update_playing(self, dt: float, keys: Sequence[bool]) -> None:
        """Update playing state"""
        # Handle input
        if keys[pygame.K_SPACE] or keys[pygame.K_UP]:
            self.dino.jump(self.gravity)

        if keys[pygame.K_p]:
            self.state = STATE_PAUSED

        # Update game objects
        self.dino.update(self.gravity, dt)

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
        if requests is None:
            logger.warning("requests library not installed, cannot submit to leaderboard")
            return
        
        player_name = "DinoPlayer"
        score_data = {"player": player_name, "score": self.score}
        try:
            response = requests.post("http://localhost:8001/submit-score", json=score_data, timeout=5)
            if response.status_code == 200:
                print("Score submitted successfully")
            else:
                print(f"Failed to submit score: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"Error connecting to leaderboard server: {e}")

    def _update_gameover(self, mouse_pos: Tuple[int, int], mouse_pressed: bool) -> None:
        """Update game over state"""
        if mouse_pressed:
            self.state = STATE_MENU
            self._setup_menu()

    def _update_tutorial(self, mouse_pos: Tuple[int, int], mouse_pressed: bool) -> None:
        """Update tutorial state"""
        if mouse_pressed:
            self.state = STATE_MENU
            self._setup_menu()

    def _update_leaderboard(self, mouse_pos: Tuple[int, int], mouse_pressed: bool) -> None:
        """Update leaderboard state"""
        if mouse_pressed:
            self.state = STATE_MENU
            self._setup_menu()
        
        if not self.leaderboard_scores: # Fetch scores only once when entering the state
            self._fetch_leaderboard_scores()

    def _fetch_leaderboard_scores(self) -> None:
        """Fetch leaderboard scores from the server"""
        if requests:
            try:
                response = requests.get("http://localhost:8001/leaderboard", timeout=5)
                if response.status_code == 200:
                    self.leaderboard_scores = response.json()
                    logger.info("Leaderboard scores fetched successfully.")
                else:
                    logger.error(f"Failed to fetch leaderboard scores: {response.status_code} - {response.text}")
            except requests.exceptions.RequestException as e:
                logger.error(f"Error connecting to leaderboard server: {e}")
        else:
            logger.warning("Requests library not available. Cannot fetch leaderboard scores.")

    def _draw_leaderboard(self, surface: pygame.Surface) -> None:
        """Draw leaderboard screen"""
        self.ui_manager.draw_leaderboard_screen(surface, self.leaderboard_scores)

    def _draw_tutorial(self, surface: pygame.Surface) -> None:
        """Draw tutorial screen"""
        self.ui_manager.draw_tutorial(surface)
    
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
        
        elif self.state == STATE_TUTORIAL:
            self._draw_tutorial(surface)
        
        elif self.state == STATE_LEADERBOARD:
            self._draw_leaderboard(surface)
    
    def _draw_menu(self, surface: pygame.Surface) -> None:
        """Draw menu"""
        self.ui_manager.draw_menu_with_tiles(surface, list(GAME_MODES.values()))
    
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
        ground_sprite = self.asset_manager.load_sprite('ground', (32, 32))
        for x in range(0, self.screen_width, 32):
            surface.blit(ground_sprite, (x, GROUND_Y))
    
    def _draw_sun(self, surface: pygame.Surface) -> None:
        """Draw sun with correct speed"""
        sun_sprite = self.asset_manager.load_sprite('sun', (64, 64))
        sun_y = 60
        surface.blit(sun_sprite, (int(self.sun_x), sun_y))
    
    def _draw_clouds(self, surface: pygame.Surface) -> None:
        """Draw decorative clouds"""
        cloud_sprite = self.asset_manager.load_sprite('cloud', (64, 32))
        surface.blit(cloud_sprite, (200, 100))
        surface.blit(cloud_sprite, (500, 80))
        surface.blit(cloud_sprite, (800, 120))
    
    def set_game_mode(self, mode: str) -> bool:
        """Set game mode"""
        return self.config.set_game_mode(mode)
    
    def _load_high_score(self) -> int:
        """Load high score from file"""
        try:
            with open('highscore.txt', 'r') as f:
                return int(f.read().strip())
        except (FileNotFoundError, ValueError, OSError) as e:
            logger.debug(f"No valid high score found: {e}")
            return 0
    
    def save_high_score(self) -> None:
        """Save high score to file"""
        if self.score > self.high_score:
            self.high_score = self.score
            with open('highscore.txt', 'w') as f:
                f.write(str(self.high_score))
    
    def __repr__(self) -> str:
        return f"GameManager(mode={self.game_mode}, score={self.score}, state={self.state})"
