# ============================================
# Game Constants - Dino Runner v2.0
# ============================================

# Window settings
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 600
WINDOW_CAPTION = "DINO RUNNER v2.0"
TARGET_FPS = 60

# Colors
COLOR_BACKGROUND = (245, 245, 245)
COLOR_GROUND = (100, 100, 100)
COLOR_TEXT = (50, 50, 50)
COLOR_WHITE = (255, 255, 255)
COLOR_BLACK = (0, 0, 0)
COLOR_CYAN = (0, 212, 255)
COLOR_ORANGE = (255, 107, 53)
COLOR_DARK = (10, 14, 39)

# Physics
GRAVITY = 0.8
JUMP_POWER = -13
MAX_FALL_SPEED = 20

# Dino
DINO_WIDTH = 64
DINO_HEIGHT = 64
DINO_START_X = 100
DINO_START_Y = 400

# Ground
GROUND_HEIGHT = 100
GROUND_Y = WINDOW_HEIGHT - GROUND_HEIGHT

# Obstacles
CACTUS_WIDTH = 40
CACTUS_HEIGHT = 72
PTERANODON_WIDTH = 80
PTERANODON_HEIGHT = 50

# Game states
STATE_MENU = 'menu'
STATE_TUTORIAL = 'tutorial'
STATE_PLAYING = 'playing'
STATE_PAUSED = 'paused'
STATE_GAMEOVER = 'gameover'

# Game modes configuration
GAME_MODES = {
    'easy': {
        'name': 'Easy',
        'speed': 1.0,
        'obstacle_frequency': 0.5,
        'score_multiplier': 1.0,
        'difficulty_level': 1,
        'sun_speed': 0.003,
        'spawn_interval': 4500
    },
    'normal': {
        'name': 'Normal',
        'speed': 1.2,
        'obstacle_frequency': 1.0,
        'score_multiplier': 1.5,
        'difficulty_level': 2,
        'sun_speed': 0.005,
        'spawn_interval': 3500
    },
    'hard': {
        'name': 'Hard',
        'speed': 1.5,
        'obstacle_frequency': 1.5,
        'score_multiplier': 2.0,
        'difficulty_level': 3,
        'sun_speed': 0.006,
        'spawn_interval': 2500
    },
    'expert': {
        'name': 'Expert',
        'speed': 2.0,
        'obstacle_frequency': 2.0,
        'score_multiplier': 3.0,
        'difficulty_level': 4,
        'sun_speed': 0.008,
        'spawn_interval': 1500
    },
    'endless': {
        'name': 'Endless',
        'speed': 1.0,
        'obstacle_frequency': 1.0,
        'score_multiplier': 5.0,
        'difficulty_level': 5,
        'sun_speed': 0.004,
        'spawn_interval': 3000
    }
}

# Default game mode
DEFAULT_MODE = 'normal'

# UI settings
BUTTON_WIDTH = 200
BUTTON_HEIGHT = 60
BUTTON_COLOR = COLOR_CYAN
BUTTON_HOVER_COLOR = COLOR_ORANGE

# Font sizes
FONT_LARGE = 48
FONT_MEDIUM = 32
FONT_SMALL = 24
FONT_TINY = 16

# Animation frames
PTERANODON_ANIMATION_FRAMES = 4
PTERANODON_BOB_SPEED = 0.05

# Time settings (milliseconds)
SCORE_INCREMENT_INTERVAL = 100
SPAWN_CHECK_INTERVAL = 1000
