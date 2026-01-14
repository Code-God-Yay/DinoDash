import argparse
import math
import os
import random
import warnings

import pygame

# Install a crash handler early so unhandled exceptions get logged
try:
    import sys as _sys  # local alias

    from src.crash_logger import \
        handle_exception as _handle_exception  # type: ignore

    _sys.excepthook = _handle_exception
except Exception:
    # if import fails, continue without crash logging
    pass

# Initialize
pygame.init()
pygame.mixer.init()

# Game directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Screen
WIDTH, HEIGHT = 800, 300
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Dino Game")

# Basic constants and game settings
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
GROUND_COLOR = (86, 61, 36)
GROUND_HEIGHT = 20

ground_y = HEIGHT - GROUND_HEIGHT
ground_shift = 0
ground_shift_target = 0
ground_shift_speed = 0.2

# Dino sizes and obstacle sizes (can be tweaked for visuals)
DINO_SIZE = (64, 64)  # make the dino larger for better visibility
DUCK_SIZE = (64, 42)
CACTUS_SIZE = (40, 72)  # scaled cactus for better challenge and matching dino size
PTERO_SIZE = (46, 30)

# Runtime settings
FPS = 60
gravity = 0.8
jump_strength = -13
game_speed = 5

clock = pygame.time.Clock()

"""
Main game loop
Handles all game states (MENU, PLAYING, PAUSED, GAMEOVER), input, and rendering.
Implements event handling for keyboard and mouse, including menu and pause UI.
"""
# A single top-level main loop is used near the bottom of the file.
# The legacy 'main()' wrapper was removed to avoid duplicate loops.
# Keys
JUMP_KEYS = (
    pygame.K_SPACE,
    pygame.K_w,
    pygame.K_UP,
    pygame.K_LSHIFT,
    pygame.K_RSHIFT,
    pygame.K_TAB,
)
DUCK_KEYS = (pygame.K_s, pygame.K_DOWN)
DEBUG_TOGGLE_KEY = pygame.K_d
SKINS = [
    (100, 100, 100),
    (200, 120, 80),
    (80, 180, 110),
]  # simple color palette for shop
beep = None
jump_sound = None
land_sound = None
hit_sound = None


# Game states
MENU, PLAYING, PAUSED, GAMEOVER = 0, 1, 2, 3
game_state = MENU


# Main menu and pause button
def draw_menu():
    screen.fill(WHITE)
    title = font.render("DINO GAME", True, BLACK)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))
    play_text = font.render("Press SPACE to Start", True, BLACK)
    screen.blit(play_text, (WIDTH // 2 - play_text.get_width() // 2, 170))
    hs_text = font.render(f"Highscore: {highscore}", True, BLACK)
    screen.blit(hs_text, (WIDTH // 2 - hs_text.get_width() // 2, 220))

    # Draw Play button (menu only)
    play_btn_rect = pygame.Rect(WIDTH // 2 - 60, 300, 120, 40)
    pygame.draw.rect(screen, (0, 150, 0), play_btn_rect, border_radius=8)
    play_label = font.render("Play", True, WHITE)
    screen.blit(play_label, (play_btn_rect.x + 36, play_btn_rect.y + 6))

    # Draw Settings button
    settings_btn_rect = pygame.Rect(WIDTH // 2 - 60, 360, 120, 34)
    pygame.draw.rect(screen, (30, 144, 255), settings_btn_rect, border_radius=8)
    settings_label = font.render("Settings (O)", True, WHITE)
    screen.blit(settings_label, (settings_btn_rect.x + 12, settings_btn_rect.y + 4))

    pygame.display.flip()
    return play_btn_rect, settings_btn_rect


def draw_pause():
    pause_overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    pause_overlay.fill((0, 0, 0, 128))
    screen.blit(pause_overlay, (0, 0))
    pause_text = font.render("PAUSED", True, WHITE)
    screen.blit(
        pause_text, (WIDTH // 2 - pause_text.get_width() // 2, HEIGHT // 2 - 40)
    )
    resume_text = font.render("Press P to Resume", True, WHITE)
    screen.blit(
        resume_text, (WIDTH // 2 - resume_text.get_width() // 2, HEIGHT // 2 + 10)
    )
    pygame.display.flip()


def load_image(path, size=None):
    """Load an image and return a Surface or None.
    - If the image has a solid-looking background, try to make it transparent.
    - If `size` is provided, scale the image.
    """
    if not os.path.exists(path):
        return None
    try:
        surf = pygame.image.load(path).convert_alpha()
        if size:
            try:
                surf = pygame.transform.scale(surf, size)
            except Exception:
                pass
        # Try to infer a background color using the corners and set colorkey if it looks like a sky blue
        try:
            w, h = surf.get_size()
            pts = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]
            total = [0, 0, 0]
            cnt = 0
            for sp in pts:
                r, g, b, a = surf.get_at(sp)
                total[0] += r
                total[1] += g
                total[2] += b
                cnt += 1
            avg = [int(total[i] / cnt) for i in range(3)]
            r, g, b = avg
            if b > 180 and r < 120 and g < 120:
                try:
                    surf.set_colorkey((r, g, b))
                except Exception:
                    pass
            else:
                # Fallback: attempt to clean background using flood fill
                try:
                    fsurf = flood_fill_remove_background(
                        surf, tolerance=36, sample_point=(0, 0)
                    )
                    if fsurf:
                        surf = fsurf
                except Exception:
                    pass
        except Exception:
            pass
        return surf
    except Exception:
        return None


def flood_fill_remove_background(surf, tolerance=40, sample_point=(0, 0)):
    """Remove a contiguous background color using flood-fill from sample_point with tolerance.
    This function returns a copy of the surface with the sampled background color
    made transparent.
    The algorithm reads a sampled pixel (e.g., top-left) and replaces
    contiguous pixels within the tolerance with alpha=0.
    Works best for small simple sprites.
    """
    if not surf:
        return surf
    try:
        w, h = surf.get_size()
        target = surf.get_at(sample_point)
        tr, tg, tb, ta = target
        # create result surface with alpha and copy pixels
        result = surf.copy().convert_alpha()
        # get pixel arrays
        for x in range(w):
            for y in range(h):
                pr, pg, pb, pa = result.get_at((x, y))
                # compute color distance
                if (
                    abs(pr - tr) <= tolerance
                    and abs(pg - tg) <= tolerance
                    and abs(pb - tb) <= tolerance
                ):
                    # Set pixel transparent
                    result.set_at((x, y), (pr, pg, pb, 0))
        return result
    except Exception:
        return surf


def remove_blue_bg_from_surface(surf):
    """Try to remove an obvious blue-like background from a surface.
    Uses corner sampling and falls back to flood-fill if necessary.
    """
    if not surf:
        return surf
    try:
        w, h = surf.get_size()
        pts = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]
        total = [0, 0, 0]
        cnt = 0
        for sp in pts:
            r, g, b, a = surf.get_at(sp)
            total[0] += r
            total[1] += g
            total[2] += b
            cnt += 1
        avg = [int(total[i] / cnt) for i in range(3)]
        r, g, b = avg
        if b > 180 and r < 120 and g < 120:
            try:
                surf.set_colorkey((r, g, b))
            except Exception:
                pass
        else:
            try:
                surf = flood_fill_remove_background(
                    surf, tolerance=36, sample_point=(0, 0)
                )
            except Exception:
                pass
    except Exception:
        pass
    return surf


def load_sound(path):
    try:
        return pygame.mixer.Sound(path)
    except Exception:
        return None


# Dino frames (handle a GIF if pillow is installed, otherwise load single image)
def load_gif_frames(path, size=None):
    frames = []
    try:
        from PIL import Image  # type: ignore

        im = Image.open(path)
        n = getattr(im, "n_frames", 1)
        for frame in range(n):
            im.seek(frame)
            frame_image = im.convert("RGBA")
            w, h = frame_image.size
            surf = pygame.image.frombuffer(
                frame_image.tobytes(), frame_image.size, "RGBA"
            ).convert_alpha()
            if size:
                surf = pygame.transform.scale(surf, size)
            frames.append(surf)
    except Exception:
        try:
            surf = pygame.image.load(path).convert_alpha()
            if size:
                surf = pygame.transform.scale(surf, size)
            frames.append(surf)
        except Exception:
            pass
    return frames


# Try loading assets from project directory
dino_run_path = os.path.join(BASE_DIR, "Dino_Run.gif")
cactus_img = load_image(os.path.join(BASE_DIR, "Cactus.png"))
ptero_img = load_image(os.path.join(BASE_DIR, "Pteranodon.png"))
dino_frames = load_gif_frames(os.path.join(BASE_DIR, "Dino_Run.gif"), size=DINO_SIZE)
# Optional duck animation
dino_duck_frames = load_gif_frames(
    os.path.join(BASE_DIR, "Dino_Duck.gif"), size=DUCK_SIZE
)
# Optional pteranodon animation (use GIF if present)
ptero_frames = load_gif_frames(os.path.join(BASE_DIR, "Pteranodon.gif"), size=None)
# Optional background image (pixel desert vector)
bg_img = load_image(
    os.path.join(
        BASE_DIR, "pixel-desert-landscape-8-bit-game-level-background-vector.jpg"
    )
)

# Auto-detect background music files in the game directory (optional)
bg_music = None
music_playing = False
# Prefer using AssetManager for music and sound management
try:
    from src.asset_manager import AssetManager

    asset_mgr = AssetManager()
except Exception:
    asset_mgr = None

# Try to use packaged music in assets/music or generate default
if asset_mgr:
    bg_music_path = asset_mgr.load_music("bg_loop")
    if bg_music_path:
        try:
            pygame.mixer.music.load(bg_music_path)
            pygame.mixer.music.set_volume(0.25)
            bg_music = bg_music_path
        except Exception:
            bg_music = None
else:
    for f in os.listdir(BASE_DIR):
        if f.lower().endswith((".mp3", ".ogg")):
            try:
                pygame.mixer.music.load(os.path.join(BASE_DIR, f))
                pygame.mixer.music.set_volume(0.25)
                bg_music = os.path.join(BASE_DIR, f)
                break
            except Exception:
                continue
    # old legacy code removed

# Ground texture optional
ground_img = load_image(os.path.join(BASE_DIR, "Ground.png"))
ground_offset = 0
# Parallax ground base speed
ground_parallax_speed = 0.1

# Background images (scan directory for backgrounds / desert themed)
bg_imgs = []
for filename in os.listdir(BASE_DIR):
    name = filename.lower()
    if any(
        k in name for k in ("bg", "background", "desert", "pixel", "sky")
    ) and filename.endswith((".png", ".jpg", ".jpeg")):
        surf = load_image(os.path.join(BASE_DIR, filename))
        if surf is not None:
            try:
                surf = pygame.transform.scale(surf, (WIDTH, HEIGHT))
            except Exception:
                pass
            bg_imgs.append(surf)

# Build simple parallax layers from detected backgrounds
bg_layers = []
bg_layer_offsets = []
bg_layer_speeds = []
current_bg_idx = 0
if bg_imgs:
    # Use found images; for each image add full and a smaller middleground
    for surf in bg_imgs:
        try:
            mid = pygame.transform.scale(surf, (int(WIDTH * 0.9), int(HEIGHT * 0.9)))
            bg_layers.append(surf)
            bg_layer_offsets.append(0)
            bg_layer_speeds.append(0.15)
            bg_layers.append(mid)
            bg_layer_offsets.append(0)
            bg_layer_speeds.append(0.35)
        except Exception:
            bg_layers.append(surf)
            bg_layer_offsets.append(0)
            bg_layer_speeds.append(0.2)
else:
    # ensure bg_img (single) is still used if present
    if bg_img:
        bg_layers = [bg_img]
        bg_layer_offsets = [0]
        bg_layer_speeds = [0.2]


def set_bg_layers_from_img(img):
    """Set `bg_layers`, offsets and speeds using a given image by creating a mid scaled copy."""
    global bg_layers, bg_layer_offsets, bg_layer_speeds
    bg_layers = []
    bg_layer_offsets = []
    bg_layer_speeds = []
    if img is None:
        return
    try:
        mid = pygame.transform.scale(img, (int(WIDTH * 0.9), int(HEIGHT * 0.9)))
        bg_layers.append(img)
        bg_layer_offsets.append(0)
        bg_layer_speeds.append(0.15)
        bg_layers.append(mid)
        bg_layer_offsets.append(0)
        bg_layer_speeds.append(0.35)
    except Exception:
        bg_layers.append(img)
        bg_layer_offsets.append(0)
        bg_layer_speeds.append(0.2)


# If bg_imgs are present, set the first one as active
if bg_imgs:
    set_bg_layers_from_img(bg_imgs[0])

current_bg_idx = 0
sun_x = 0.0
sun_speed = 0.012  # much slower sun movement
sun_y = 60.0
sun_radius = 36

"""
Spawn/difficulty timers
last_spawn_time: timestamp of last cactus spawn
base_cactus_interval: base interval (ms) between cacti
cactus_spawn_interval: current interval (ms) between cacti (decreases with difficulty)
last_ptero_spawn: timestamp of last pteranodon spawn
ptero_spawn_interval: current interval (ms) between pteranodons (decreases with difficulty)
"""
last_spawn_time = pygame.time.get_ticks()
base_cactus_interval = 1500
cactus_spawn_interval = base_cactus_interval  # initial milliseconds between cacti
last_ptero_spawn = pygame.time.get_ticks()
ptero_spawn_interval = 5000  # initial milliseconds between pteros
last_score_tick = pygame.time.get_ticks()  # for timed score increments

# Obstacles rectangles (positions will be set using rects from images)
# Obstacle lists (now support multiple obstacles and spawning)
cacti = []
pteros = []


def spawn_cactus(x=None):
    """
    Spawn a cactus obstacle at a given x position (or offscreen).
    Appends a new cactus dict to the cacti list.
    """
    if cactus_img:
        rect = cactus_img.get_rect(
            topleft=(
                x or WIDTH + random.randint(800, 1400),
                ground_y - cactus_img.get_height(),
            ),
        )
    else:
        rect = pygame.Rect(
            x or WIDTH + random.randint(800, 1400),
            ground_y - CACTUS_SIZE[1],
            CACTUS_SIZE[0],
            CACTUS_SIZE[1],
        )
    cacti.append({"rect": rect, "img": cactus_img})
    return rect


def spawn_ptero(x=None, y=None):
    """
    Spawn a pteranodon obstacle, optionally specify y height.
    Appends a new pteranodon dict to the pteros list.
    """
    # Default y is above the ground by a random amount so pteros fly across the screen
    default_y = int(ground_y - random.randint(80, 140))
    if ptero_img:
        rect = ptero_img.get_rect(
            topleft=(
                x or WIDTH + random.randint(1200, 2200),
                y or default_y,
            ),
        )
    else:
        rect = pygame.Rect(
            x or WIDTH + random.randint(1200, 2200),
            y or random.randint(120, 160),
            40,
            20,
        )
    # add bobbing params for visual flight
    pteros.append(
        {
            "rect": rect,
            "img": ptero_img,
            "base_y": rect.y,
            "bob_phase": random.uniform(0, 6.28),
            "bob_amp": random.uniform(6, 18),
            "bob_speed": random.uniform(0.03, 0.08),
        }
    )
    return rect


def initialize_obstacles():
    """Initialize obstacles with proper global state (called once before main loop)."""
    global cactus_img, ptero_img
    if cactus_img:
        # avoid modifying original surface usage by scaling a copy
        try:
            cactus_img = pygame.transform.scale(cactus_img, CACTUS_SIZE)
        except Exception:
            pass
        # initial spawn to fill screen
        for _ in range(2):
            spawn_cactus(WIDTH + random.randint(200, 1000))
    else:
        for _ in range(2):
            spawn_cactus(WIDTH + random.randint(200, 1000))

    if ptero_img:
        # scale ptero image to size for consistency & spawn
        try:
            ptero_img = pygame.transform.scale(ptero_img, PTERO_SIZE)
        except Exception:
            pass
        for _ in range(1):
            spawn_ptero(WIDTH + random.randint(1200, 2000), random.randint(100, 160))
    else:
        for _ in range(1):
            spawn_ptero(WIDTH + random.randint(1200, 2000), random.randint(100, 160))


# Call this right before the main game loop to initialize obstacles
# (Moved to after game_loop definition to ensure all globals are ready)

# Environment and clouds (use Cloud.png or fallback to composed circles)
cloud_img = load_image(os.path.join(BASE_DIR, "Cloud.png"))
clouds = []
for _ in range(3):
    if cloud_img:
        # random scale
        s = random.uniform(0.6, 1.4)
        surf = pygame.transform.scale(
            cloud_img, (int(cloud_img.get_width() * s), int(cloud_img.get_height() * s))
        )
        rect = surf.get_rect(topleft=(random.randint(0, WIDTH), random.randint(20, 80)))
        clouds.append({"rect": rect, "surf": surf, "speed": random.uniform(0.4, 1.2)})
    else:
        # fallback: compose a cloud from multiple circles
        surf = pygame.Surface((80, 50), flags=pygame.SRCALPHA)
        surf.fill((0, 0, 0, 0))
        for i in range(4):
            rr = random.randint(14, 26)
            pygame.draw.circle(surf, WHITE, (20 * i + 10, 25), rr)
        rect = surf.get_rect(topleft=(random.randint(0, WIDTH), random.randint(20, 80)))
        clouds.append({"rect": rect, "surf": surf, "speed": random.uniform(0.4, 1.2)})
day = True
cycle_timer = 0
next_palette_flip = 700

# Score
score = 0
last_diff_score = -1  # track last score milestone when difficulty changed
font = pygame.font.SysFont(None, 36)

# Dino runtime state
if dino_frames:
    dino_frame_index = 0
    dino_anim_timer = 0
    dino_anim_speed = 6  # ticks per frame (lower is faster)
    dino_image = dino_frames[0]
else:
    dino_frame_index = 0
    dino_anim_timer = 0
    dino_anim_speed = 10
    dino_image = None

# Duck runtime
if dino_duck_frames:
    dino_duck_frame_index = 0
    dino_duck_anim_timer = 0
    dino_duck_anim_speed = 6
else:
    dino_duck_frame_index = 0
    dino_duck_anim_timer = 0
    dino_duck_anim_speed = 10

dino_rect = pygame.Rect(50, ground_y - DINO_SIZE[1], DINO_SIZE[0], DINO_SIZE[1])
# Physics runtime variables
dino_y = float(dino_rect.top)
dino_velocity = 0.0
is_jumping = False
jump_held = False
ducking = False
fast_fall_visual = False
last_is_jumping = False
# Pteranodon runtime frames
if ptero_frames:
    ptero_frame_index = 0
    ptero_anim_timer = 0
    ptero_anim_speed = 8
    # scale ptero frames to PTERO_SIZE for consistent visuals
    try:
        ptero_frames = [pygame.transform.scale(f, PTERO_SIZE) for f in ptero_frames]
    except Exception:
        pass
else:
    ptero_frame_index = 0
    ptero_anim_timer = 0
    ptero_anim_speed = 10
    ptero_frames = []


def collides_masked(rect_a, surf_a, rect_b, surf_b):
    # If both surfaces exist, use pixel-perfect mask collision
    try:
        if surf_a is not None and surf_b is not None:
            surf_a_aligned = align_surface_to_rect(surf_a, rect_a)
            surf_b_aligned = align_surface_to_rect(surf_b, rect_b)
            if surf_a_aligned is not None and surf_b_aligned is not None:
                mask_a = pygame.mask.from_surface(surf_a_aligned)
                mask_b = pygame.mask.from_surface(surf_b_aligned)
            else:
                return rect_a.colliderect(rect_b)
            offset = (rect_b.left - rect_a.left, rect_b.top - rect_a.top)
            return mask_a.overlap(mask_b, offset) is not None
    except Exception:
        pass
    # fallback to rect collision
    return rect_a.colliderect(rect_b)


def align_surface_to_rect(surf, rect, align="bottomleft"):
    """Return a surface matching rect.size with surf blitted aligned to bottom-left.
    This makes masks match the rect size while keeping
    the sprite visually aligned to the bottom edge used for collision.
    """
    if surf is None:
        return None
    try:
        w, h = rect.size
        if (surf.get_width(), surf.get_height()) == (w, h):
            return surf
        out = pygame.Surface((w, h), flags=pygame.SRCALPHA)
        out.fill((0, 0, 0, 0))
        # bottom-left align: x=0, y = rect.height - surf.height
        x = 0
        y = max(0, h - surf.get_height())
        out.blit(surf, (x, y))
        return out
    except Exception:
        return surf


def draw_mask_overlay(rect, surf, color=(255, 0, 0), alpha=120):
    """Draw a semi-transparent mask overlay for `surf` aligned to `rect` onto the screen.
    Only used by debug overlay mode.
    """
    if surf is None:
        return
    try:
        aligned = align_surface_to_rect(surf, rect)
        if aligned is None:
            return
        m = pygame.mask.from_surface(aligned)
        overlay = m.to_surface(setcolor=color, unsetcolor=(0, 0, 0, 0)).convert_alpha()
        overlay.set_alpha(alpha)
        screen.blit(overlay, (rect.left, rect.top))
    except Exception:
        pass


# Sanitize loaded sprites for blue background
if cactus_img:
    cactus_img = remove_blue_bg_from_surface(cactus_img)
    # attempt flood-fill background removal too (more aggressive)
    try:
        cactus_img = flood_fill_remove_background(cactus_img)
    except Exception:
        pass
if ptero_img:
    ptero_img = remove_blue_bg_from_surface(ptero_img)
    try:
        ptero_img = flood_fill_remove_background(ptero_img)
    except Exception:
        pass
if dino_frames:
    dino_frames = [remove_blue_bg_from_surface(f) for f in dino_frames]
    dino_frames = [flood_fill_remove_background(f) for f in dino_frames]
if dino_duck_frames:
    dino_duck_frames = [remove_blue_bg_from_surface(f) for f in dino_duck_frames]
    dino_duck_frames = [flood_fill_remove_background(f) for f in dino_duck_frames]
if ptero_frames:
    ptero_frames = [remove_blue_bg_from_surface(f) for f in ptero_frames]
    ptero_frames = [flood_fill_remove_background(f) for f in ptero_frames]
if ground_img:
    # try to remove blue background from ground img too
    ground_img = remove_blue_bg_from_surface(ground_img)
    try:
        ground_img = flood_fill_remove_background(ground_img)
    except Exception:
        pass

# Settings overlay helper


def draw_settings_overlay():
    """Draw semi-modal settings overlay and return interactive rects for elements"""
    overlay = pygame.Surface((WIDTH, HEIGHT), flags=pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))

    box_w, box_h = 540, 360
    box_x = WIDTH // 2 - box_w // 2
    box_y = HEIGHT // 2 - box_h // 2
    panel = pygame.Rect(box_x, box_y, box_w, box_h)
    pygame.draw.rect(screen, (245, 245, 245), panel, border_radius=8)
    pygame.draw.rect(screen, (200, 200, 200), panel, 2, border_radius=8)

    y = box_y + 24
    title = font.render("Settings", True, BLACK)
    screen.blit(title, (box_x + 20, y))
    y += 44

    # Music enabled toggle
    music_rect = pygame.Rect(box_x + 20, y, 220, 34)
    pygame.draw.rect(screen, (230, 230, 230), music_rect, border_radius=6)
    music_state = "On" if settings and settings.music_enabled else "Off"
    music_label = font.render(f"Music: {music_state}", True, BLACK)
    screen.blit(music_label, (music_rect.x + 8, music_rect.y + 6))
    # Music volume slider
    vol_rect = pygame.Rect(box_x + 260, y, 260, 34)
    pygame.draw.rect(screen, (240, 240, 240), vol_rect, border_radius=6)
    if settings:
        filled = int((settings.music_volume or 0) * (vol_rect.w - 8))
        pygame.draw.rect(
            screen,
            (30, 144, 255),
            (vol_rect.x + 4, vol_rect.y + 4, filled, vol_rect.h - 8),
            border_radius=6,
        )
        vol_label = font.render(
            f"Music Volume: {int((settings.music_volume or 0) * 100)}%", True, BLACK
        )
    else:
        vol_label = font.render("Music Volume: N/A", True, BLACK)
    screen.blit(vol_label, (vol_rect.x + 8, vol_rect.y + 6))
    y += 54

    # SFX toggle + volume
    sfx_rect = pygame.Rect(box_x + 20, y, 220, 34)
    pygame.draw.rect(screen, (230, 230, 230), sfx_rect, border_radius=6)
    sfx_state = "On" if settings and settings.sfx_enabled else "Off"
    sfx_label = font.render(f"SFX: {sfx_state}", True, BLACK)
    screen.blit(sfx_label, (sfx_rect.x + 8, sfx_rect.y + 6))
    sfxv_rect = pygame.Rect(box_x + 260, y, 260, 34)
    pygame.draw.rect(screen, (240, 240, 240), sfxv_rect, border_radius=6)
    if settings:
        filled2 = int((settings.sfx_volume or 0) * (sfxv_rect.w - 8))
        pygame.draw.rect(
            screen,
            (120, 200, 120),
            (sfxv_rect.x + 4, sfxv_rect.y + 4, filled2, sfxv_rect.h - 8),
            border_radius=6,
        )
        sfx_vol_label = font.render(
            f"SFX Volume: {int((settings.sfx_volume or 0) * 100)}%", True, BLACK
        )
    else:
        sfx_vol_label = font.render("SFX Volume: N/A", True, BLACK)
    screen.blit(sfx_vol_label, (sfxv_rect.x + 8, sfxv_rect.y + 6))
    y += 54

    # Difficulty selector
    diff_rect = pygame.Rect(box_x + 20, y, 340, 34)
    pygame.draw.rect(screen, (240, 240, 240), diff_rect, border_radius=6)
    diff_label = font.render(
        f"Difficulty: {settings.difficulty if settings else 'normal'}", True, BLACK
    )
    screen.blit(diff_label, (diff_rect.x + 8, diff_rect.y + 6))
    y += 54

    # Show FPS toggle
    fps_rect = pygame.Rect(box_x + 20, y, 220, 34)
    pygame.draw.rect(screen, (230, 230, 230), fps_rect, border_radius=6)
    fps_state = "On" if settings and getattr(settings, "show_fps", False) else "Off"
    fps_label = font.render(f"Show FPS: {fps_state}", True, BLACK)
    screen.blit(fps_label, (fps_rect.x + 8, fps_rect.y + 6))
    y += 54

    # Skin preview and choice
    skin_x = box_x + 20
    skin_y = y
    screen.blit(font.render("Skin:", True, BLACK), (skin_x, skin_y))
    skin_x += 60
    skin_rects = []
    for i, skin in enumerate(SKINS):
        r = pygame.Rect(skin_x + i * 64, skin_y - 6, 48, 48)
        pygame.draw.rect(screen, skin, r, border_radius=6)
        if settings and i == settings.skin_index:
            pygame.draw.rect(screen, (255, 215, 0), r, 3, border_radius=6)
        skin_rects.append((i, r))
    y += 80

    # Bottom row: Save & Close
    save_rect = pygame.Rect(box_x + box_w - 160, box_y + box_h - 56, 64, 36)
    close_rect = pygame.Rect(box_x + box_w - 84, box_y + box_h - 56, 64, 36)
    pygame.draw.rect(screen, (60, 179, 113), save_rect, border_radius=6)
    pygame.draw.rect(screen, (200, 100, 100), close_rect, border_radius=6)
    screen.blit(font.render("Save", True, WHITE), (save_rect.x + 10, save_rect.y + 6))
    screen.blit(font.render("Close", True, WHITE), (close_rect.x + 6, close_rect.y + 6))

    return {
        "music_rect": music_rect,
        "vol_rect": vol_rect,
        "sfx_rect": sfx_rect,
        "sfxv_rect": sfxv_rect,
        "diff_rect": diff_rect,
        "fps_rect": fps_rect,
        "skin_rects": skin_rects,
        "save_rect": save_rect,
        "close_rect": close_rect,
        "panel": panel,
    }


# Shop and Game States
show_shop = False
in_settings = False
settings_btn_rect = None
ui_focus = {"music": False, "sfx": False}
game_state = MENU  # MENU | PLAYING | PAUSED | GAMEOVER
game_started = False
show_game_over = False
pause_text = "PAUSED"

# Highscore persistence
HIGHSCORE_FILE = os.path.join(BASE_DIR, "highscore.txt")


def load_highscore():
    try:
        with open(HIGHSCORE_FILE, "r") as f:
            return int(f.read().strip())
    except Exception:
        return 0


def save_highscore(score_val):
    try:
        with open(HIGHSCORE_FILE, "w") as f:
            f.write(str(score_val))
    except Exception:
        pass


highscore = load_highscore()

# Settings (persisted to config.json)
try:
    from src.settings import Settings

    CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
    settings = Settings.load(CONFIG_PATH)
except Exception:
    settings = None


debug_overlay = False
# Silence pkg_resources deprecation warning (comes from pygame internals)
warnings.filterwarnings("ignore", "pkg_resources is deprecated", category=UserWarning)

# Ensure there is a default dino color so rendering during import doesn't fail
if "dino_color" not in globals():
    dino_color = SKINS[0] if SKINS else (100, 100, 100)

# Game loop
# The main loop runs only when this file is executed as a script. Importing
# the module will no longer start the game automatically, making it safe
# to `import Dino` for tools, tests, or other modules.
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Dino Runner Game (Legacy Entry Point)"
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug mode (print FPS and debug info)",
    )
    args = parser.parse_args()

    debug_mode = args.debug

    initialize_obstacles()  # Initialize obstacles before game starts
    running = True
    while running:
        # Auto-start background music if present
        if bg_music and not music_playing:
            try:
                pygame.mixer.music.play(-1)
                music_playing = True
            except Exception:
                music_playing = False
        # Clear the screen each frame to avoid sprite trails (fills with sky color depending on day/night)
        screen.fill((200, 200, 255) if day else (50, 50, 100))

        # Background: multi-layer parallax if available, otherwise single image/color
        cycle_timer += 1
        # animate ground shift toward target
        if abs(ground_shift - ground_shift_target) > 0.01:
            if ground_shift < ground_shift_target:
                ground_shift += ground_shift_speed
            else:
                ground_shift -= ground_shift_speed
        effective_ground_y = ground_y + int(ground_shift)
        if bg_layers:
            for i, layer in enumerate(bg_layers):
                lw = layer.get_width()
                # offset
                offs = int(bg_layer_offsets[i] % lw)
                screen.blit(layer, (-offs, 0))
                screen.blit(layer, (lw - offs, 0))
                # scroll
                bg_layer_offsets[i] = int(
                    (bg_layer_offsets[i] + bg_layer_speeds[i]) % lw
                )
                # pyright: ignore[reportArgumentType, reportCallIssue]
            # day/night tint overlay
            if not day:
                overlay = pygame.Surface((WIDTH, HEIGHT), flags=pygame.SRCALPHA)
                overlay.fill((20, 20, 50, 160))
                screen.blit(overlay, (0, 0))
        else:
            if bg_img:
                screen.blit(bg_img, (0, 0))
            else:
                screen.fill((200, 200, 255) if day else (50, 50, 100))
        # Ground (draw before sprites so sprites are above it)
        if ground_img:
            pygame.draw.rect(
                screen, GROUND_COLOR, (0, effective_ground_y, WIDTH, GROUND_HEIGHT)
            )
        else:
            pygame.draw.rect(
                screen, GROUND_COLOR, (0, effective_ground_y, WIDTH, GROUND_HEIGHT)
            )
        # Sun/moon animation: move slowly and sink slightly each frame
        sun_x = (sun_x + sun_speed) % (WIDTH + 200) - 100
        # slowly sink the sun for extra movement
        sun_y += 0.01
        if day:
            pygame.draw.circle(screen, (255, 240, 60), (int(sun_x), sun_y), sun_radius)
        else:
            pygame.draw.circle(
                screen, (220, 220, 255), (int(sun_x), sun_y), sun_radius - 6
            )

        # compute play button position when showing menu (allows event handling before drawing)
        play_btn_rect = (
            pygame.Rect(WIDTH // 2 - 60, 320, 120, 40) if game_state == MENU else None
        )
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.VIDEORESIZE:
                WIDTH, HEIGHT = event.w, event.h
                screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
                # rescale backgrounds
                if bg_imgs:
                    new_bg_imgs = []
                    for surf in bg_imgs:
                        try:
                            new_bg_imgs.append(
                                pygame.transform.scale(surf, (WIDTH, HEIGHT))
                            )
                        except Exception:
                            new_bg_imgs.append(surf)
                    bg_imgs = new_bg_imgs
                    set_bg_layers_from_img(bg_imgs[current_bg_idx])
                if ground_img:
                    try:
                        ground_img = pygame.transform.scale(
                            ground_img, (WIDTH, ground_img.get_height())
                        )
                    except Exception:
                        pass
                # Update ground_y if the window dimensions changed, and ensure the dino sits on ground
                ground_y = HEIGHT - GROUND_HEIGHT
                if not game_started and not is_jumping:
                    dino_rect.top = ground_y - dino_rect.height
                    dino_y = float(dino_rect.top)

            # Key handling (start/jump/shop/duck)
            # If settings overlay is active, handle its interaction first
            if in_settings:
                rects = draw_settings_overlay()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    pos = event.pos
                    if settings:
                        # Music toggle
                        if rects["music_rect"].collidepoint(pos):
                            settings.music_enabled = not settings.music_enabled
                            if not settings.music_enabled:
                                try:
                                    pygame.mixer.music.pause()
                                except Exception:
                                    pass
                            else:
                                try:
                                    if asset_mgr:
                                        asset_mgr.play_music(
                                            "bg_loop", volume=settings.music_volume
                                        )
                                except Exception:
                                    pass
                        # Music volume slider
                        elif rects["vol_rect"].collidepoint(pos):
                            rel = pos[0] - rects["vol_rect"].x - 4
                            width = rects["vol_rect"].w - 8
                            settings.music_volume = max(
                                0.0, min(1.0, rel / max(1, width))
                            )
                            try:
                                pygame.mixer.music.set_volume(settings.music_volume)
                            except Exception:
                                if asset_mgr:
                                    asset_mgr.set_music_volume(settings.music_volume)
                        # SFX toggle
                        elif rects["sfx_rect"].collidepoint(pos):
                            settings.sfx_enabled = not settings.sfx_enabled
                        elif rects["sfxv_rect"].collidepoint(pos):
                            rel = pos[0] - rects["sfxv_rect"].x - 4
                            width = rects["sfxv_rect"].w - 8
                            settings.sfx_volume = max(
                                0.0, min(1.0, rel / max(1, width))
                            )
                        # Difficulty cycling
                        elif rects["diff_rect"].collidepoint(pos):
                            opts = ["easy", "normal", "hard"]
                            idx = (
                                opts.index(settings.difficulty)
                                if settings.difficulty in opts
                                else 1
                            )
                            settings.difficulty = opts[(idx + 1) % len(opts)]
                        # Skin selection
                        else:
                            for idx, r in rects["skin_rects"]:
                                if r.collidepoint(pos):
                                    settings.skin_index = idx
                                    break
                        # Save/Close
                        if rects["save_rect"].collidepoint(pos):
                            if settings is not None:
                                try:
                                    settings.save(CONFIG_PATH)
                                except Exception:
                                    pass
                            in_settings = False
                        if rects["close_rect"].collidepoint(pos):
                            # Reload settings from disk to revert unsaved changes
                            try:
                                from src.settings import Settings as _S

                                settings = _S.load(CONFIG_PATH)
                            except Exception:
                                pass
                            in_settings = False
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_o, pygame.K_ESCAPE):
                        # Close overlay (save)
                        if settings is not None:
                            try:
                                settings.save(CONFIG_PATH)
                            except Exception:
                                pass
                        in_settings = False
                # While in settings, skip other key handling
                continue

            if event.type == pygame.KEYDOWN:
                # Toggle shop (P key to avoid conflict with duck S)
                if event.key == pygame.K_p:
                    show_shop = not show_shop
                # Toggle debug overlay
                if event.key == DEBUG_TOGGLE_KEY:
                    debug_overlay = not debug_overlay
                # Show settings with O
                if event.key == pygame.K_o and game_state == MENU:
                    in_settings = True
                # Cycle background images
                if event.key == pygame.K_b and bg_imgs:
                    current_bg_idx = (current_bg_idx + 1) % len(bg_imgs)
                    set_bg_layers_from_img(bg_imgs[current_bg_idx])
                # Toggle background music
                if event.key == pygame.K_m and bg_music:
                    if music_playing:
                        pygame.mixer.music.pause()
                        music_playing = False
                    else:
                        try:
                            pygame.mixer.music.play(-1)
                            music_playing = True
                        except Exception:
                            music_playing = False

                # Start game or jump
                if event.key in JUMP_KEYS and not show_shop:
                    if not game_started:
                        # start or restart the game
                        game_started = True
                        show_game_over = False
                        score = 0
                        # reset dino image/rect
                        dino_rect.size = DINO_SIZE
                        dino_rect.top = effective_ground_y - DINO_SIZE[1]
                        dino_y = float(dino_rect.top)
                        dino_velocity = 0
                        is_jumping = False
                        jump_held = False
                        ducking = False
                        dino_frame_index = 0
                        dino_anim_timer = 0
                        dino_duck_frame_index = 0
                        dino_duck_anim_timer = 0
                        ptero_frame_index = 0
                        ptero_anim_timer = 0
                        # Move existing obstacles off-screen and reset lists
                        for item in list(cacti):
                            try:
                                item["rect"].x = WIDTH + random.randint(800, 1400)
                            except Exception:
                                pass
                        for item in list(pteros):
                            try:
                                item["rect"].x = WIDTH + random.randint(1200, 2000)
                            except Exception:
                                pass
                    else:
                        # jump during gameplay (begin)
                        if not is_jumping and not ducking:
                            dino_velocity = jump_strength
                            is_jumping = True
                            jump_held = True
                            # Play sounds via AssetManager or fallback global
                            played = False
                            if asset_mgr:
                                s = asset_mgr.get_sound("jump_sound")
                                if s:
                                    try:
                                        s.play()
                                        played = True
                                    except Exception:
                                        played = False
                            if not played:
                                if "jump_sound" in globals() and jump_sound:
                                    jump_sound.play()
                                elif beep:
                                    beep.play()

                # Duck start (S or Down arrow). If mid-air, act as fast-fall.
                if event.key in DUCK_KEYS and game_started:
                    if not is_jumping:
                        ducking = True
                        # shrink hitbox and image (on ground)
                        dino_rect.size = DUCK_SIZE
                        dino_rect.top = effective_ground_y - DUCK_SIZE[1]
                        dino_y = float(dino_rect.top)
                        fast_fall_visual = False
                    else:
                        # Fast-fall: push dino towards ground; only visual scales
                        dino_velocity = max(dino_velocity, abs(gravity) * 6)
                        fast_fall_visual = True

            if event.type == pygame.KEYUP:
                # Stop holding jump (affects variable jump)
                if event.key in JUMP_KEYS:
                    jump_held = False
                # Stop ducking
                if event.key in DUCK_KEYS:
                    if ducking:
                        ducking = False
                        dino_rect.size = DINO_SIZE
                        dino_rect.top = effective_ground_y - DINO_SIZE[1]
                        dino_y = float(dino_rect.top)
                    # stop any fast-fall visuals
                    fast_fall_visual = False

            # Shop click
            if show_shop and event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos
                for i, skin in enumerate(SKINS):
                    if 150 + i * 100 <= x <= 190 + i * 100 and 100 <= y <= 140:
                        dino_color = skin
                        show_shop = False

            # Menu click handling (Play button)
            if event.type == pygame.MOUSEBUTTONDOWN and game_state == MENU:
                if play_btn_rect and play_btn_rect.collidepoint(event.pos):
                    # Start game
                    game_started = True
                    show_game_over = False
                    score = 0
                    last_score_tick = pygame.time.get_ticks()
                    for item in list(cacti):
                        try:
                            item["rect"].x = WIDTH + random.randint(800, 1400)
                        except Exception:
                            pass
                    for item in list(pteros):
                        try:
                            item["rect"].x = WIDTH + random.randint(1200, 2000)
                        except Exception:
                            pass
                # Settings button
                if (
                    "settings_btn_rect" in globals()
                    and settings_btn_rect
                    and settings_btn_rect.collidepoint(event.pos)
                ):
                    # Open settings overlay
                    in_settings = True
                    # Reset temp UI state
                    ui_focus = {"music": False, "sfx": False}

        if show_shop:
            screen.fill((230, 230, 230))
            shop_text = font.render("Choose your Dino Skin:", True, BLACK)
            screen.blit(shop_text, (WIDTH // 2 - 120, 50))
            for i, skin in enumerate(SKINS):
                rect = pygame.Rect(150 + i * 100, 100, 40, 40)
                pygame.draw.rect(screen, skin, rect)
                # Click to select skin
                if event.type == pygame.MOUSEBUTTONDOWN and rect.collidepoint(
                    event.pos
                ):
                    if settings:
                        settings.skin_index = i
                        settings.save(CONFIG_PATH)
                    show_shop = False
            pygame.display.update()
            continue

        # If game not started, show start / game over screen and skip updates

        if not game_started:
            # ensure dino sits on current ground
            if not is_jumping:
                dino_rect.top = effective_ground_y - dino_rect.height
            if game_state == MENU:
                # Show the menu screen with play and settings button
                play_btn_rect, settings_btn_rect = draw_menu()
                # draw settings overlay if active
                if in_settings:
                    draw_settings_overlay()
                continue
            if show_game_over:
                msg = font.render(f"Game Over! Final Score: {score}", True, BLACK)
                sub = font.render("Press SPACE to play again", True, BLACK)
                screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 2 - 30))
                screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, HEIGHT // 2 + 10))
            else:
                start = font.render("Press SPACE to start", True, BLACK)
                screen.blit(
                    start, (WIDTH // 2 - start.get_width() // 2, HEIGHT // 2 - 10)
                )
            # Draw dino and static obstacles (optional)
            if dino_image:
                screen.blit(dino_image, dino_rect)
            else:
                pygame.draw.rect(screen, dino_color, dino_rect)
            # Draw a sample cactus if any exist (else nothing)
            if cacti:
                if cactus_img:
                    screen.blit(cactus_img, cacti[0]["rect"])
                else:
                    pygame.draw.rect(screen, BLACK, cacti[0]["rect"])
            # Draw a sample ptero if any exist
            if pteros:
                if ptero_img:
                    screen.blit(ptero_img, pteros[0]["rect"])
                else:
                    pygame.draw.rect(screen, BLACK, pteros[0]["rect"])
            score_text = font.render(f"Score: {score}", True, BLACK)
            screen.blit(score_text, (10, 10))
            pygame.display.update()
            clock.tick(FPS)
            continue

        # Dino physics (only when game_started)
        # Variable jump: while jump is held and dino is moving up, reduce gravity to allow higher jump
        if jump_held and dino_velocity < 0:
            effective_gravity = gravity * 0.45
        else:
            effective_gravity = gravity

        dino_velocity += effective_gravity
        # Use a float y for physics but apply to dino_rect
        dino_y += dino_velocity
        dino_rect.top = int(dino_y)
        if dino_rect.top >= effective_ground_y - dino_rect.height:
            dino_rect.top = effective_ground_y - dino_rect.height
            dino_y = float(dino_rect.top)
            is_jumping = False
            # landing
            if "last_is_jumping" in globals() and last_is_jumping:
                if "land_sound" in globals() and land_sound:
                    land_sound.play()
            jump_held = False
            # Reset fast-fall visuals/ducking on landing
            fast_fall_visual = False
        # capture last is_jumping state for sound detection
        last_is_jumping = is_jumping

        # If ducking while in midair, ensure we don't snap hitbox into ground
        if ducking and not is_jumping:
            dino_rect.top = effective_ground_y - dino_rect.height

        # Obstacles
        # Progressive speed scaling with score
        base_speed_cactus = 5
        base_speed_ptero = 7
        speed_multiplier = 1 + (score // 100) * 0.05
        cactus_speed = int(base_speed_cactus * speed_multiplier)
        ptero_speed = int(base_speed_ptero * speed_multiplier)

        # Move and update cacti list relative to ground and speed
        for item in list(cacti):
            rect = item["rect"]
            rect.x -= cactus_speed
            rect.top = effective_ground_y - rect.height
            if rect.x < -rect.width - 10:
                cacti.remove(item)
                score += 1

        # Spawn new cactus based on spawn interval
        if pygame.time.get_ticks() - last_spawn_time > cactus_spawn_interval:
            spawn_cactus()
            last_spawn_time = pygame.time.get_ticks()

        # Move pteranodons
        for item in list(pteros):
            rect = item["rect"]
            # Horizontal movement
            rect.x -= ptero_speed
            # Optional bobbing for flying effect
            if "bob_phase" in item:
                item["bob_phase"] += item.get("bob_speed", 0.04)
                rect.y = int(
                    item.get("base_y", rect.y)
                    + math.sin(item["bob_phase"]) * item.get("bob_amp", 8)
                )
            if rect.x < -rect.width - 40:
                pteros.remove(item)
                score += 1
        if pygame.time.get_ticks() - last_ptero_spawn > ptero_spawn_interval:
            spawn_ptero()
            last_ptero_spawn = pygame.time.get_ticks()

        # Update score every second while game is active
        if game_started:
            now = pygame.time.get_ticks()
            if now - last_score_tick >= 1000:
                # Add one point per elapsed second (handles lag)
                add = (now - last_score_tick) // 1000
                score += int(add)
                last_score_tick += int(add) * 1000

        # Difficulty progression
        # As score increases, decrease spawn intervals and add more obstacles
        if score > 0 and score % 100 == 0 and score != last_diff_score:
            # Decrease spawn intervals (minimum limits)
            cactus_spawn_interval = max(400, cactus_spawn_interval - 30)
            ptero_spawn_interval = max(800, ptero_spawn_interval - 60)
            # Add more cacti every 300 points (up to 3)
            if score % 300 == 0 and len(cacti) < 3:
                spawn_cactus()
                last_diff_score = score
            # Add more pteranodons every 500 points (up to 2)
            if score % 500 == 0 and len(pteros) < 2:
                spawn_ptero()

        # Clouds
        for cloud in clouds:
            # Move cloud left by its speed
            cloud["rect"].x -= int(cloud["speed"])
            # If cloud moves offscreen, respawn at right with new y and speed
            if cloud["rect"].x < -cloud["rect"].width:
                cloud["rect"].x = WIDTH + random.randint(0, 100)
                cloud["rect"].y = random.randint(20, 80)
                cloud["speed"] = random.uniform(0.4, 1.2)
            # Draw cloud (image or fallback surface)
            screen.blit(cloud["surf"], cloud["rect"])
        # ground parallax tile
        if ground_img:
            # move ground offset based on ptero_speed for subtle parallax
            ground_offset = (
                ground_offset - ground_parallax_speed * cactus_speed
            ) % ground_img.get_width()
            # tile across screen width
            gw = ground_img.get_width()
            for i in range(-1, WIDTH // gw + 2):
                # Draw ground image with its top aligned to the effective ground y
                screen.blit(ground_img, (i * gw + ground_offset, effective_ground_y))

        # Day/Night palette inversion based on score milestones
        if score >= next_palette_flip:
            day = not day
            next_palette_flip += 700
            # animate ground shift when switching day/night
            if not day:
                # move ground down during night
                ground_shift_target = 12
            else:
                ground_shift_target = 0

        # Collision (only when game_started)
        # Determine collidable surfaces and check collisions
        # Check cactus collisions first (fatal)
        fatal_collision = False
        for item in cacti:
            rect = item["rect"]
            surf = item["img"]
            if collides_masked(dino_rect, dino_image, rect, surf):
                # fatal collision with cactus
                fatal_collision = True
                game_started = False
                show_game_over = True
                game_state = GAMEOVER
                if score > highscore:
                    highscore = score
                    save_highscore(highscore)
                if "hit_sound" in globals() and hit_sound:
                    hit_sound.play()
                print("Game Over! Final Score:", score)
                break

        # If no fatal cactus collision, check ptero collisions (push player down instead of fatal)
        if not fatal_collision:
            for item in pteros:
                rect = item["rect"]
                surf = item["img"]
                if collides_masked(dino_rect, dino_image, rect, surf):
                    # Push the player downward if hit by ptero
                    push_force = 8
                    dino_velocity = max(dino_velocity, push_force)
                    is_jumping = False
                    # Remove the ptero so it doesn't repeatedly collide
                    try:
                        pteros.remove(item)
                    except Exception:
                        pass
                    # Play hit sound for ptero bump but don't end the game
                    if "hit_sound" in globals() and hit_sound:
                        hit_sound.play()
                    break

        # Draw
        # Draw images if available, otherwise rect fallback
        # Dino animation: duck frames preferred if ducking
        if ducking or fast_fall_visual:
            if dino_duck_frames:
                dino_duck_anim_timer += 1
                if dino_duck_anim_timer >= dino_duck_anim_speed:
                    dino_duck_anim_timer = 0
                    dino_duck_frame_index = (dino_duck_frame_index + 1) % len(
                        dino_duck_frames
                    )
                dino_image = dino_duck_frames[dino_duck_frame_index]
            elif dino_frames:
                # scale a running frame into duck size
                current_frame = dino_frames[dino_frame_index]
                dino_image = pygame.transform.scale(current_frame, DUCK_SIZE)
            else:
                dino_image = None
        else:
            if dino_frames:
                # animate run frames
                dino_anim_timer += 1
                if dino_anim_timer >= dino_anim_speed:
                    dino_anim_timer = 0
                    dino_frame_index = (dino_frame_index + 1) % len(dino_frames)
                current_frame = dino_frames[dino_frame_index]
                if is_jumping:
                    dino_image = pygame.transform.scale(current_frame, DINO_SIZE)
                else:
                    dino_image = current_frame
            else:
                dino_image = None

        if dino_image:
            # Align sprite visually so its bottom lines up with the rect bottom
            blit_x = dino_rect.left
            blit_y = dino_rect.top
            try:
                if dino_image.get_height() != dino_rect.height:
                    blit_y = dino_rect.bottom - dino_image.get_height()
            except Exception:
                pass
            screen.blit(dino_image, (blit_x, blit_y))
        else:
            pygame.draw.rect(screen, dino_color, dino_rect)

        # Draw multiple cacti
        for item in cacti:
            rect = item["rect"]
            img = item["img"]
            if img:
                screen.blit(img, rect)
            else:
                pygame.draw.rect(screen, BLACK, rect)
        # Pteranodon animation and drawing (multiple)
        if ptero_frames and len(ptero_frames) > 0:
            ptero_anim_timer += 1
            if ptero_anim_timer >= ptero_anim_speed:
                ptero_anim_timer = 0
                ptero_frame_index = (ptero_frame_index + 1) % len(ptero_frames)
        for item in pteros:
            rect = item["rect"]
            img = item["img"]
            if ptero_frames and img is not None and len(ptero_frames) > 0:
                screen.blit(ptero_frames[ptero_frame_index], rect)
            elif img:
                screen.blit(img, rect)
            else:
                pygame.draw.rect(screen, BLACK, rect)
        score_text = font.render(f"Score: {score}", True, BLACK)
        screen.blit(score_text, (10, 10))

        # Show FPS in HUD if enabled in settings
        try:
            if settings and getattr(settings, "show_fps", False):
                fps_text = font.render(f"FPS: {int(clock.get_fps())}", True, BLACK)
                screen.blit(fps_text, (10, 36))
        except Exception:
            pass

        # Debug overlay
        if debug_overlay:
            dbg_font = pygame.font.SysFont(None, 20)
            dbg_lines = [
                f"FPS: {int(clock.get_fps())}",
                f"Score: {score}",
                f"Dino: ({dino_rect.left}, {dino_rect.top})",
                f"Cacti: {len(cacti)}",
                f"Pteros: {len(pteros)}",
                f"Duck: {ducking}",
                f"IsJump: {is_jumping}",
            ]
            for i, line in enumerate(dbg_lines):
                t = dbg_font.render(line, True, BLACK)
                screen.blit(t, (WIDTH - 220, 10 + i * 18))
            # draw rect overlays for dino and all obstacles
            pygame.draw.rect(screen, (255, 0, 0), dino_rect, 1)
            for item in cacti:
                pygame.draw.rect(screen, (0, 255, 0), item["rect"], 1)
            for item in pteros:
                pygame.draw.rect(screen, (0, 125, 255), item["rect"], 1)
            # mask overlays for pixel-perfect visualization
            if dino_image is not None:
                draw_mask_overlay(dino_rect, dino_image, (255, 100, 100), 120)
            if cactus_img is not None:
                for item in cacti:
                    draw_mask_overlay(item["rect"], item["img"], (200, 255, 200), 120)
            # For pteranodon mask overlay, prefer using the first frame or the static image
            ptero_mask_surf = None
            if ptero_frames and len(ptero_frames) > 0:
                ptero_mask_surf = ptero_frames[0]
            elif ptero_img is not None:
                ptero_mask_surf = ptero_img
            if ptero_mask_surf is not None:
                for item in pteros:
                    draw_mask_overlay(
                        item["rect"], ptero_mask_surf, (255, 200, 255), 120
                    )

        pygame.display.update()
        clock.tick(FPS)

    pygame.quit()
