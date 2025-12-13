"""
═══════════════════════════════════════════════════════════════════════════
DINO RUNNER v2.0 - GAME CONSTANTS & CONFIGURATION
═══════════════════════════════════════════════════════════════════════════

Comprehensive constants module defining all game parameters, physics values,
asset locations, deployment configurations, and texture pack information.

This module is a single source of truth for all game configuration values,
ensuring consistency across the entire application and enabling easy tweaking
of game mechanics without modifying core game logic.

Features:
- Game physics and mechanics constants
- Display and UI configuration
- Game mode definitions with difficulty scaling
- Asset and texture pack management
- Deployment platform configurations (AWS, Tiiny.host, etc.)
- Performance and optimization settings
- Security and validation constraints
"""

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 1: WINDOW & DISPLAY CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

"""
Window settings control the game display properties, resolution, and FPS.
These values ensure consistent rendering across different platforms and
resolution scales.
"""

WINDOW_WIDTH = 1200                    # Canvas width in pixels
WINDOW_HEIGHT = 600                    # Canvas height in pixels
WINDOW_CAPTION = "DINO RUNNER v2.0"    # Window title bar text
TARGET_FPS = 60                        # Target frames per second
WINDOW_RESIZABLE = False               # Allow window resizing
VSYNC_ENABLED = True                   # Vertical sync for smooth rendering

# Display scaling for different screen densities
PIXEL_SCALE_NORMAL = 1.0               # 1x scale for standard displays
PIXEL_SCALE_HIGH_DPI = 1.5             # 1.5x scale for high DPI screens
PIXEL_SCALE_ULTRA_HD = 2.0             # 2x scale for ultra HD displays

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 2: COLOR PALETTE & STYLING
# ═══════════════════════════════════════════════════════════════════════════

"""
Color constants used throughout the game. Using a centralized palette
ensures consistent styling and makes theme changes trivial.
RGB values range from 0-255.
"""

# Primary colors
COLOR_BACKGROUND = (245, 245, 245)     # Light neutral background
COLOR_GROUND = (100, 100, 100)         # Ground/terrain color
COLOR_TEXT = (50, 50, 50)              # Primary text color
COLOR_WHITE = (255, 255, 255)          # Pure white for contrast
COLOR_BLACK = (0, 0, 0)                # Pure black for deep contrast
COLOR_CYAN = (0, 212, 255)             # Accent cyan for UI elements
COLOR_ORANGE = (255, 107, 53)          # Accent orange for highlights
COLOR_DARK = (10, 14, 39)              # Dark theme background

# Game mode colors (difficulty indicator)
COLOR_EASY = (76, 175, 80)             # Green - Easy difficulty
COLOR_NORMAL = (33, 150, 243)          # Blue - Normal difficulty
COLOR_HARD = (255, 152, 0)             # Orange - Hard difficulty
COLOR_EXPERT = (244, 67, 54)           # Red - Expert difficulty
COLOR_ENDLESS = (156, 39, 176)         # Purple - Endless mode

# UI element colors
COLOR_BUTTON_DEFAULT = (66, 133, 244)  # Default button color
COLOR_BUTTON_HOVER = (58, 120, 220)    # Button hover state
COLOR_BUTTON_ACTIVE = (50, 107, 196)   # Button pressed state
COLOR_BUTTON_DISABLED = (200, 200, 200)# Disabled button color

# Status indicator colors
COLOR_SUCCESS = (76, 175, 80)          # Green for success
COLOR_ERROR = (244, 67, 54)            # Red for errors
COLOR_WARNING = (255, 193, 7)          # Yellow for warnings
COLOR_INFO = (33, 150, 243)            # Blue for info messages

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 3: PHYSICS & MECHANICS
# ═══════════════════════════════════════════════════════════════════════════

"""
Physics constants control game mechanics. These values are used in
calculations for gravity, collision detection, and movement mechanics.
All values are carefully tuned for balanced gameplay.
"""

# Gravity and movement
GRAVITY = 0.8                          # Acceleration due to gravity (pixels/frame²)
JUMP_POWER = -13                       # Initial jump velocity (negative = upward)
MAX_FALL_SPEED = 20                    # Terminal velocity (max downward speed)
JUMP_DURATION_FRAMES = 15              # Frames to hold jump apex

# Movement physics
DINO_ACCELERATION = 0.5                # Horizontal acceleration rate
DINO_MAX_SPEED = 8                     # Maximum horizontal movement speed
DINO_DECELERATION = 0.3                # Horizontal deceleration rate

# Collision detection
COLLISION_MARGIN = 5                   # Pixels of margin for collision box
COLLISION_CHECK_INTERVAL = 16          # Milliseconds between collision checks (1000/60)

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 4: PLAYER CHARACTER (DINO) CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

"""
Dino player configuration. These values define the player character's
dimensions, starting position, and animation properties.
"""

DINO_WIDTH = 64                        # Player width in pixels
DINO_HEIGHT = 64                       # Player height in pixels
DINO_START_X = 100                     # Starting X position (left edge)
DINO_START_Y = 400                     # Starting Y position (on ground)
DINO_COLOR = (34, 139, 34)             # Forest green for dino

# Animation frames for dino sprite
DINO_ANIMATION_FRAMES = 4              # Number of running animation frames
DINO_ANIMATION_SPEED = 5               # Frame change interval (game frames)

# Dino jump animation
DINO_JUMP_FRAMES = 6                   # Number of jump animation frames
DINO_JUMP_ANIMATION_SPEED = 3          # Jump animation frame interval

# Dino death animation
DINO_DEATH_ANIMATION_FRAMES = 8        # Frames in death animation sequence
DINO_DEATH_ANIMATION_SPEED = 4         # Death animation playback speed

# Dino state tracking
DINO_STATE_IDLE = 'idle'              # Standing still
DINO_STATE_RUNNING = 'running'        # Running/walking
DINO_STATE_JUMPING = 'jumping'        # Mid-jump
DINO_STATE_FALLING = 'falling'        # Falling after jump
DINO_STATE_DEAD = 'dead'              # Collided with obstacle

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 5: ENVIRONMENT & GROUND
# ═══════════════════════════════════════════════════════════════════════════

"""
Ground and environment configuration. These values define the playable
area dimensions and ground physics.
"""

GROUND_HEIGHT = 100                    # Height of ground platform (pixels)
GROUND_Y = WINDOW_HEIGHT - GROUND_HEIGHT  # Y coordinate of ground level
GROUND_COLOR = (139, 69, 19)           # Brown color for ground

# Parallax scrolling background
BACKGROUND_SCROLL_SPEED_SLOW = 0.3    # Background layer 1 speed multiplier
BACKGROUND_SCROLL_SPEED_MEDIUM = 0.6  # Background layer 2 speed multiplier
BACKGROUND_SCROLL_SPEED_FAST = 1.0    # Background layer 3 speed multiplier

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 6: OBSTACLES & ENEMIES
# ═══════════════════════════════════════════════════════════════════════════

"""
Obstacle configuration for cacti and pteranodons. These values define
obstacle dimensions, speeds, and spawn mechanics.
"""

# Cactus obstacles
CACTUS_WIDTH = 40                      # Cactus width in pixels
CACTUS_HEIGHT = 72                     # Cactus height in pixels
CACTUS_COLOR = (34, 139, 34)           # Green for cactus

# Pteranodon flying obstacles
PTERANODON_WIDTH = 80                  # Pteranodon width in pixels
PTERANODON_HEIGHT = 50                 # Pteranodon height in pixels
PTERANODON_COLOR = (100, 100, 100)     # Gray for pteranodon
PTERANODON_ANIMATION_FRAMES = 4        # Wing flap animation frames
PTERANODON_BOB_SPEED = 0.05            # Up/down bobbing motion speed
PTERANODON_BOB_AMPLITUDE = 20          # Vertical motion range (pixels)

# Obstacle spawning
OBSTACLE_SPAWN_DISTANCE = 1250         # Pixels ahead where obstacles spawn
OBSTACLE_DESPAWN_DISTANCE = -100       # Pixels past screen where obstacles remove
MIN_OBSTACLE_SPACING = 150             # Minimum pixels between obstacles

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 7: GAME STATES
# ═══════════════════════════════════════════════════════════════════════════

"""
Game state constants define the major states the game can be in.
State management controls game flow and UI visibility.
"""

STATE_MENU = 'menu'                    # Main menu state
STATE_TUTORIAL = 'tutorial'            # Tutorial/help state
STATE_PLAYING = 'playing'              # Active gameplay state
STATE_PAUSED = 'paused'                # Game paused state
STATE_GAMEOVER = 'gameover'            # Game over / death state
STATE_LOADING = 'loading'              # Loading assets state
STATE_SETTINGS = 'settings'            # Settings menu state
STATE_LEADERBOARD = 'leaderboard'      # Leaderboard view state
STATE_TEXTURE_PACK = 'texture_pack'    # Texture pack selector state

# Valid state transitions (prevents invalid state changes)
VALID_STATE_TRANSITIONS = {
    STATE_MENU: [STATE_PLAYING, STATE_TUTORIAL, STATE_SETTINGS, STATE_TEXTURE_PACK, STATE_LEADERBOARD],
    STATE_TUTORIAL: [STATE_MENU, STATE_PLAYING],
    STATE_PLAYING: [STATE_PAUSED, STATE_GAMEOVER],
    STATE_PAUSED: [STATE_PLAYING, STATE_MENU],
    STATE_GAMEOVER: [STATE_MENU, STATE_PLAYING],
    STATE_LOADING: [STATE_MENU, STATE_PLAYING],
    STATE_SETTINGS: [STATE_MENU],
    STATE_LEADERBOARD: [STATE_MENU],
    STATE_TEXTURE_PACK: [STATE_MENU],
}

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 8: GAME MODES & DIFFICULTY SCALING
# ═══════════════════════════════════════════════════════════════════════════

"""
Comprehensive game mode configuration. Each mode has scaling parameters
that adjust game speed, obstacle frequency, and score multipliers.
All modes are carefully balanced for engaging gameplay at each difficulty.
"""

GAME_MODES = {
    'easy': {
        'name': 'Easy',
        'description': 'Perfect for learning and relaxation',
        'speed': 1.0,                   # Base game speed multiplier
        'obstacle_frequency': 0.5,      # 50% of normal obstacle spawn rate
        'score_multiplier': 1.0,        # 1x score earned
        'difficulty_level': 1,          # Difficulty rank (1-5)
        'sun_speed': 0.003,             # Background animation speed
        'spawn_interval': 4500,         # Milliseconds between obstacle spawns
        'color': COLOR_EASY,            # Mode indicator color
        'icon': '🟢',                   # Mode emoji icon
        'min_players': 0,               # Minimum player level
    },
    'normal': {
        'name': 'Normal',
        'description': 'Classic Dino Runner experience',
        'speed': 1.2,
        'obstacle_frequency': 1.0,
        'score_multiplier': 1.5,
        'difficulty_level': 2,
        'sun_speed': 0.005,
        'spawn_interval': 3500,
        'color': COLOR_NORMAL,
        'icon': '🔵',
        'min_players': 1,
    },
    'hard': {
        'name': 'Hard',
        'description': 'Challenging pace with frequent obstacles',
        'speed': 1.5,
        'obstacle_frequency': 1.5,
        'score_multiplier': 2.0,
        'difficulty_level': 3,
        'sun_speed': 0.006,
        'spawn_interval': 2500,
        'color': COLOR_HARD,
        'icon': '🟠',
        'min_players': 5,
    },
    'expert': {
        'name': 'Expert',
        'description': 'Extreme speed and chaos',
        'speed': 2.0,
        'obstacle_frequency': 2.0,
        'score_multiplier': 3.0,
        'difficulty_level': 4,
        'sun_speed': 0.008,
        'spawn_interval': 1500,
        'color': COLOR_EXPERT,
        'icon': '🔴',
        'min_players': 50,
    },
    'endless': {
        'name': 'Endless',
        'description': 'Progressive difficulty increases over time',
        'speed': 1.0,                   # Starts at 1.0, increases
        'obstacle_frequency': 1.0,      # Increases with time
        'score_multiplier': 5.0,
        'difficulty_level': 5,
        'sun_speed': 0.004,
        'spawn_interval': 3000,         # Decreases over time
        'color': COLOR_ENDLESS,
        'icon': '🟣',
        'min_players': 100,
    }
}

DEFAULT_MODE = 'normal'                # Default mode when game starts
MODE_UNLOCK_SCORES = {                 # Scores needed to unlock modes
    'easy': 0,
    'normal': 0,
    'hard': 1000,
    'expert': 5000,
    'endless': 10000,
}

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 9: TEXTURE PACKS & VISUAL ASSETS
# ═══════════════════════════════════════════════════════════════════════════

"""
Texture pack configuration allows players to customize game appearance.
Each texture pack can override default colors, sprites, and animations.
New packs can be easily added without code changes.
"""

TEXTURE_PACKS = {
    'default': {
        'name': 'Classic',
        'description': 'Original game theme',
        'author': 'Dino Runner Team',
        'version': '1.0',
        'dino_color': (34, 139, 34),         # Forest green
        'background_color': (245, 245, 245),
        'ground_color': (139, 69, 19),
        'obstacle_color': (150, 75, 0),
        'enabled': True,
    },
    'dark': {
        'name': 'Dark Mode',
        'description': 'Eye-friendly dark theme',
        'author': 'Dino Runner Team',
        'version': '1.0',
        'dino_color': (100, 200, 150),
        'background_color': (20, 20, 30),
        'ground_color': (40, 40, 50),
        'obstacle_color': (150, 150, 160),
        'enabled': True,
    },
    'neon': {
        'name': 'Neon',
        'description': 'Vibrant neon cyberpunk theme',
        'author': 'Dino Runner Team',
        'version': '1.0',
        'dino_color': (0, 255, 127),         # Neon cyan-green
        'background_color': (20, 20, 40),
        'ground_color': (255, 0, 127),      # Neon pink
        'obstacle_color': (0, 255, 255),    # Neon cyan
        'enabled': True,
    },
    'forest': {
        'name': 'Forest',
        'description': 'Natural forest environment',
        'author': 'Dino Runner Team',
        'version': '1.0',
        'dino_color': (34, 139, 34),
        'background_color': (144, 238, 144),
        'ground_color': (101, 67, 33),
        'obstacle_color': (85, 107, 47),
        'enabled': True,
    },
    'ocean': {
        'name': 'Ocean',
        'description': 'Deep blue ocean theme',
        'author': 'Dino Runner Team',
        'version': '1.0',
        'dino_color': (0, 191, 255),        # Deep sky blue
        'background_color': (173, 216, 230),
        'ground_color': (25, 25, 112),     # Midnight blue
        'obstacle_color': (0, 0, 139),     # Dark blue
        'enabled': True,
    },
}

DEFAULT_TEXTURE_PACK = 'default'
TEXTURE_PACK_DIRECTORY = 'assets/texture_packs'

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 10: UI & BUTTON CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

"""
User interface constants for buttons, menus, and on-screen elements.
These values ensure consistent sizing and spacing throughout the UI.
"""

# Button dimensions and styling
BUTTON_WIDTH = 200
BUTTON_HEIGHT = 60
BUTTON_COLOR = COLOR_BUTTON_DEFAULT
BUTTON_HOVER_COLOR = COLOR_BUTTON_HOVER
BUTTON_ACTIVE_COLOR = COLOR_BUTTON_ACTIVE
BUTTON_TEXT_COLOR = COLOR_WHITE
BUTTON_BORDER_RADIUS = 10              # Rounded corner radius
BUTTON_BORDER_WIDTH = 2                # Border thickness

# Menu positioning
MENU_MARGIN = 40                       # Distance from screen edge
MENU_ITEM_SPACING = 30                 # Vertical space between menu items
MENU_BACKGROUND_ALPHA = 230            # Transparency of menu background

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 11: FONT CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

"""
Font size constants for consistent typography throughout the game.
These values ensure readable text at all UI elements and maintain
visual hierarchy.
"""

FONT_LARGE = 48                        # Main titles, big text
FONT_MEDIUM = 32                       # Subtitles, important info
FONT_SMALL = 24                        # Regular UI text
FONT_TINY = 16                         # Small UI text, labels
FONT_DEFAULT = 24                      # Default font size
FONT_NAME = 'Arial'                    # Font family name (None = system default)

# App tiles (game mode selector) - NOW DEFINED AFTER FONT_SMALL
TILE_WIDTH = 150
TILE_HEIGHT = 150
TILE_PADDING = 20                      # Space between tiles
TILE_BORDER_WIDTH = 3
TILE_ICON_SIZE = 64
TILE_TITLE_SIZE = FONT_SMALL           # Now defined!
TILE_CORNER_RADIUS = 15

# Font colors and styling
FONT_BOLD = True                       # Use bold font weight
FONT_COLOR = COLOR_TEXT                # Default font color
FONT_COLOR_LIGHT = (200, 200, 200)     # Light font color
FONT_COLOR_DARK = (50, 50, 50)         # Dark font color

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 12: ANIMATION PARAMETERS
# ═══════════════════════════════════════════════════════════════════════════

"""
Animation timing and frame parameters control character and environment
animations. These values ensure smooth, responsive animations at 60 FPS.
"""

# General animation speeds
ANIMATION_SPEED_SLOW = 10              # Frame interval for slow animations
ANIMATION_SPEED_NORMAL = 5             # Frame interval for normal speed
ANIMATION_SPEED_FAST = 2               # Frame interval for fast animations

# Pteranodon animation
PTERANODON_ANIMATION_FRAMES = 4        # Wing flap animation frames
PTERANODON_BOB_SPEED = 0.05            # Vertical bobbing speed

# Sun/background animation
SUN_ANIMATION_SPEED = 5                # Frame interval for sun animation

# Menu UI animations
UI_FADE_SPEED = 0.05                   # Fade in/out transparency change
UI_SLIDE_SPEED = 20                    # Pixel movement per frame
UI_PULSE_SPEED = 0.1                   # Scale pulse speed

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 13: TIMING & INTERVALS
# ═══════════════════════════════════════════════════════════════════════════

"""
Time-based constants control game loop timing and event scheduling.
These values ensure consistent game pacing across different frame rates.
"""

SCORE_INCREMENT_INTERVAL = 100         # Milliseconds per point earned
SPAWN_CHECK_INTERVAL = 1000            # Milliseconds between spawn checks
HIT_INVINCIBILITY_DURATION = 1000      # Milliseconds of invincibility after hit

# Game timing
GAME_TICK_MS = 1000 // TARGET_FPS      # Milliseconds per frame (16.67ms @ 60FPS)
GAME_SECOND = TARGET_FPS               # Frames per second
GAME_MINUTE = TARGET_FPS * 60          # Frames per minute

# Menu animation timing
MENU_TRANSITION_TIME = 500             # Milliseconds for state transitions
BUTTON_ANIMATION_TIME = 200            # Milliseconds for button animations

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 14: SCORING SYSTEM
# ═══════════════════════════════════════════════════════════════════════════

"""
Scoring configuration determines how points are earned. The system rewards
players based on survival time, difficulty level, and achievements.
"""

# Base scoring
SCORE_PER_FRAME = 1                    # Points earned per game frame
SCORE_OBSTACLE_DODGE = 50              # Bonus for dodging obstacles
SCORE_MODE_MULTIPLIER = True           # Apply mode multiplier to score

# Achievement scores
SCORE_FIRST_GAME = 100                 # Bonus for first game completion
SCORE_HIGH_SCORE_BEAT = 500            # Bonus for beating high score
SCORE_PERFECT_RUN = 1000               # Bonus for completing without hits

# Combo system
SCORE_COMBO_MULTIPLIER = 1.1           # Multiplier per consecutive dodge
MAX_COMBO_COUNT = 100                  # Maximum combo before reset

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 15: DEPLOYMENT CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

"""
Deployment platform configuration for AWS, Tiiny.host, and other platforms.
This allows the game to adapt to different hosting environments.
"""

# AWS Configuration
AWS_ENABLED = True
AWS_REGION = 'us-east-1'
AWS_S3_BUCKET = 'dino-runner-assets'
AWS_DYNAMODB_TABLE = 'dino-runner-scores'
AWS_LAMBDA_API_ENDPOINT = 'https://api.dino-runner.aws'
AWS_CLOUDFRONT_DOMAIN = 'd1234567890.cloudfront.net'
AWS_ACCESS_LOG_ENABLED = True

# Tiiny.host Configuration
TIINY_ENABLED = True
TIINY_UPLOAD_ENDPOINT = 'https://tiiny.host/upload'
TIINY_MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB limit
TIINY_SUPPORTED_FORMATS = ['zip', 'tar', 'gz']

# Platform auto-detection
PLATFORM_AUTO_DETECT = True
PLATFORM_OVERRIDE = None               # Force specific platform

DEPLOYMENT_PLATFORMS = {
    'github-pages': {
        'name': 'GitHub Pages',
        'api_endpoint': 'https://api.github.com',
        'leaderboard_endpoint': '/leaderboard',
        'enabled': True,
    },
    'netlify': {
        'name': 'Netlify',
        'api_endpoint': 'https://api.netlify.com',
        'leaderboard_endpoint': '/.netlify/functions/leaderboard',
        'enabled': True,
    },
    'vercel': {
        'name': 'Vercel',
        'api_endpoint': 'https://api.vercel.com',
        'leaderboard_endpoint': '/api/leaderboard',
        'enabled': True,
    },
    'aws': {
        'name': 'AWS',
        'api_endpoint': AWS_LAMBDA_API_ENDPOINT,
        'leaderboard_endpoint': '/leaderboard',
        'enabled': AWS_ENABLED,
    },
    'tiiny': {
        'name': 'Tiiny.host',
        'api_endpoint': 'https://tiiny.host/api',
        'leaderboard_endpoint': '/leaderboard',
        'enabled': TIINY_ENABLED,
    },
}

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 16: SECURITY & VALIDATION
# ═══════════════════════════════════════════════════════════════════════════

"""
Security constants enforce validation rules and prevent exploits.
These values protect against cheating and data manipulation.
"""

# Name validation
MAX_PLAYER_NAME_LENGTH = 32
MIN_PLAYER_NAME_LENGTH = 1
VALID_NAME_CHARACTERS = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -_'

# Score validation
MAX_REASONABLE_SCORE = 1000000         # Prevent suspiciously high scores
MAX_SCORE_PER_FRAME = 10               # Reasonable max points per frame
MAX_SESSION_DURATION = 3600            # Seconds in a session (1 hour)

# API rate limiting
API_RATE_LIMIT_REQUESTS = 100
API_RATE_LIMIT_WINDOW = 60             # Seconds

# Data encryption
DATA_ENCRYPTION_ENABLED = True
DATA_COMPRESSION_ENABLED = True

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 17: PERFORMANCE OPTIMIZATION
# ═══════════════════════════════════════════════════════════════════════════

"""
Performance constants control optimization features like object pooling,
lazy loading, and rendering optimization.
"""

# Object pooling
OBJECT_POOL_SIZE = 100                 # Pre-allocated game objects
OBSTACLE_POOL_INITIAL_SIZE = 50

# Memory management
ENABLE_GARBAGE_COLLECTION = True
GC_CHECK_INTERVAL = 1000               # Milliseconds between GC checks

# Rendering optimization
ENABLE_DIRTY_RECT = True               # Only update changed screen regions
ENABLE_SPRITE_BATCHING = True          # Batch render similar objects
ENABLE_FRUSTUM_CULLING = True          # Skip off-screen object updates

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 18: LOGGING & DEBUG
# ═══════════════════════════════════════════════════════════════════════════

"""
Debug and logging configuration for development and troubleshooting.
Can be disabled in production builds.
"""

DEBUG_MODE = False                     # Enable debug mode
DEBUG_SHOW_COLLISION_BOXES = False     # Visualize collision detection
DEBUG_SHOW_FPS = False                 # Display frame rate counter
DEBUG_SHOW_MEMORY_USAGE = False        # Display memory consumption
DEBUG_LOGGING_ENABLED = True           # Enable log messages
LOG_LEVEL = 'INFO'                     # Log level (DEBUG, INFO, WARNING, ERROR)
LOG_FILE_PATH = 'logs/dino_runner.log' # Log file location

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 19: ACCESSIBILITY
# ═══════════════════════════════════════════════════════════════════════════

"""
Accessibility features ensure the game is playable for users with
different abilities and preferences.
"""

# Color blindness support
COLORBLIND_MODE_ENABLED = False
COLORBLIND_MODE_DEUTERANOPIA = 'deuteranopia'  # Red-green
COLORBLIND_MODE_PROTANOPIA = 'protanopia'      # Red-green variant
COLORBLIND_MODE_TRITANOPIA = 'tritanopia'      # Blue-yellow

# Screen reader support
SCREEN_READER_ENABLED = False
SCREEN_READER_VERBOSITY = 'normal'     # normal, verbose, quiet

# Visual assistance
HIGH_CONTRAST_MODE = False
LARGER_UI_ELEMENTS = False
TEXT_TO_SPEECH_ENABLED = False

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 20: METADATA & VERSIONING
# ═══════════════════════════════════════════════════════════════════════════

"""
Game metadata and version information for tracking and identification.
"""

GAME_VERSION = '2.0.0'
GAME_BUILD_NUMBER = 20250104
GAME_BUILD_DATE = '2025-01-04'
GAME_AUTHOR = 'Dino Runner Development Team'
GAME_LICENSE = 'MIT'
GAME_WEBSITE = 'https://dino-runner.dev'
GAME_GITHUB_REPO = 'https://github.com/username/dino-runner'

# API versioning
API_VERSION = 'v1'
API_COMPATIBILITY_VERSIONS = ['v1', 'v0.9']  # Supported API versions

# Config validation
CONFIG_VERSION = 2                     # Current config format version
CONFIG_MIN_COMPATIBLE_VERSION = 1      # Minimum compatible version
