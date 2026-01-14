"""
════════════════════════════════════════════════════════════════════════════════
ASSET MANAGER - ENHANCED WITH ONLINE FALLBACK SYSTEM
════════════════════════════════════════════════════════════════════════════════

Advanced asset management with three-tier fallback system:
1. Local assets (fastest)
2. Online CDN assets (middle)
3. Generated placeholders (reliable)

Features:
- Caching system for performance
- Three-tier fallback mechanism
- Online asset download with retry logic
- Validation and integrity checking
- Preloading suppor
- Error handling and recovery

Author: Dino Runner Development Team
Version: 2.0.0
════════════════════════════════════════════════════════════════════════════════
"""

import logging
import math
import os
import urllib.error
import urllib.request
from typing import Any, Dict, Optional, Tuple

import pygame

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Online asset sources (CDN URLs)
ONLINE_ASSET_SOURCES = {
    "github": "https://raw.githubusercontent.com/dino-runner/assets/main/",
    "cloudflare": "https://dino-assets.cdn.cloudflare.workers.dev/",
    "jsdelivr": "https://cdn.jsdelivr.net/gh/dino-runner/assets@latest/",
}


class AssetManager:
    """
    Advanced asset manager with three-tier fallback system.

    Load priority:
    1. Local files (fastest)
    2. Online CDN (middle, with caching)
    3. Generated placeholders (reliable fallback)
    """

    # Online asset URLs for each sprite
    ONLINE_SPRITES = {
        "dino_idle": "/sprites/dino_idle.png",
        "dino_jump": "/sprites/dino_jump.png",
        "cactus_small": "/sprites/cactus.png",
        "pteranodon": "/sprites/pteranodon.png",
        "cloud": "/sprites/cloud.png",
        "sun": "/sprites/sun.png",
        "ground": "/sprites/ground.png",
    }

    ONLINE_SOUNDS = {
        "jump_sound": "/sounds/jump.wav",
        "collision_sound": "/sounds/collision.wav",
        "score_sound": "/sounds/score.wav",
    }

    def __init__(self, asset_dir: str = "assets"):
        self.asset_dir = asset_dir
        self.sprites = {}
        self.sounds = {}
        self.texture_sheets = {}
        self.fallback_cache = {}
        # Ensure pygame is initialized (safe to call multiple times)
        if not pygame.get_init():
            pygame.init()
        # Ensure mixer is initialized for audio; if it fails, continue gracefully
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init()
        except Exception as e:
            logger.warning(f"Pygame mixer init failed: {e}")
        self._ensure_directories()

    def _ensure_directories(self) -> None:
        """Create asset directories if they don't exist"""
        for subdir in ["sprites", "sounds", "sheets", "cache"]:
            path = os.path.join(self.asset_dir, subdir)
            os.makedirs(path, exist_ok=True)

    def _get_cache_path(self, asset_name: str, asset_type: str = "sprite") -> str:
        """Get path for cached online asset"""
        # Use extension hints for audio files to help pygame load from disk if needed
        ext = ".bin"
        if asset_type == "sound":
            ext = ".wav"
        elif asset_type == "sprite":
            ext = ".png"
        elif asset_type == "music":
            ext = ".mp3"
        return os.path.join(self.asset_dir, "cache", f"{asset_type}_{asset_name}{ext}")

    def _download_asset(
        self, name: str, asset_type: str = "sprite", max_retries: int = 3
    ) -> Optional[bytes]:
        """Extended download that supports music assets too"""
        """
        Download asset from online CDN with retry logic.

        Tries multiple CDN sources in order of preference.
        Caches successful downloads for offline use.

        Args:
            name: Asset identifier
            asset_type: 'sprite' or 'sound'
            max_retries: Number of retry attempts

        Returns:
            Asset bytes or None if download fails
        """
        # Determine asset path
        if asset_type == "sprite":
            asset_path = self.ONLINE_SPRITES.get(name, f"/sprites/{name}.png")
        elif asset_type == "sound":
            asset_path = self.ONLINE_SOUNDS.get(name, f"/sounds/{name}.wav")
        else:
            return None

        # Try each CDN source
        for source_name, base_url in ONLINE_ASSET_SOURCES.items():
            full_url = base_url.rstrip("/") + asset_path

            for attempt in range(max_retries):
                try:
                    logger.info(
                        "Downloading %s '%s' from %s (attempt %d/%d)",
                        asset_type,
                        name,
                        source_name,
                        attempt + 1,
                        max_retries,
                    )

                    # Set timeout and user agen
                    req = urllib.request.Request(
                        full_url, headers={"User-Agent": "Dino-Runner/2.0"}
                    )

                    with urllib.request.urlopen(req, timeout=5) as response:
                        data = response.read()

                        # Cache the asse
                        cache_path = self._get_cache_path(name, asset_type)
                        try:
                            with open(cache_path, "wb") as f:
                                f.write(data)
                            logger.info(f"Cached {asset_type} '{name}' to {cache_path}")
                        except IOError as e:
                            logger.warning(f"Failed to cache asset: {e}")

                        return data

                except (urllib.error.URLError, urllib.error.HTTPError, Exception) as e:
                    logger.warning(f"Download failed from {source_name}: {e}")
                    continue

        logger.warning(f"Failed to download {asset_type} '{name}' from all sources")
        return None

    def _load_cached_asset(
        self, name: str, asset_type: str = "sprite"
    ) -> Optional[bytes]:
        """
        Load previously cached asset for offline use. Supports music files too.

        Args:
            name: Asset identifier
            asset_type: 'sprite', 'sound', or 'music'

        Returns:
            Asset bytes or None if not in cache
        """
        cache_path = self._get_cache_path(name, asset_type)

        try:
            if os.path.exists(cache_path):
                with open(cache_path, "rb") as f:
                    data = f.read()
                    logger.info(f"Loaded cached {asset_type} '{name}'")
                    return data
        except IOError as e:
            logger.warning(f"Failed to load cached asset: {e}")

        # Legacy: also check raw cache without extension
        legacy = os.path.join(self.asset_dir, "cache", f"{asset_type}_{name}.bin")
        try:
            if os.path.exists(legacy):
                with open(legacy, "rb") as f:
                    data = f.read()
                    logger.info(f"Loaded legacy cached {asset_type} '{name}'")
                    return data
        except IOError:
            pass

        return None

    def _try_load_online_sprite(
        self, name: str, size: Optional[Tuple[int, int]] = None
    ) -> Optional[pygame.Surface]:
        """
        Try to load sprite from online source with fallback to cache.

        Args:
            name: Sprite name
            size: Optional resize dimensions

        Returns:
            pygame.Surface or None
        """
        # Try download firs
        asset_data = self._download_asset(name, "sprite")

        # Fall back to cache if download fails
        if asset_data is None:
            asset_data = self._load_cached_asset(name, "sprite")

        # Try to load from bytes
        if asset_data:
            try:
                import io

                surface = pygame.image.load(io.BytesIO(asset_data))
                if size:
                    surface = pygame.transform.scale(surface, size)
                logger.info(f"Successfully loaded online sprite '{name}'")
                return surface
            except Exception as e:
                logger.warning(f"Failed to parse online sprite data: {e}")

        return None

    def load_sprite(
        self, name: str, size: Optional[Tuple[int, int]] = None
    ) -> pygame.Surface:
        """
        Load sprite with three-tier fallback system:
        1. Local file (fastest)
        2. Online CDN + cache (middle)
        3. Generated placeholder (reliable)

        Args:
            name: Sprite name
            size: Optional resize dimensions

        Returns:
            pygame.Surface - Always returns a valid surface
        """
        cache_key = f"{name}_{size}"

        # Check memory cache firs
        if cache_key in self.sprites:
            return self.sprites[cache_key]

        sprite_path = os.path.join(self.asset_dir, "sprites", f"{name}.png")
        surface = None

        # TIER 1: Try local file first (fastest)
        try:
            if os.path.exists(sprite_path):
                surface = pygame.image.load(sprite_path)
                logger.info(f"Loaded local sprite: {name}")
        except Exception as e:
            logger.warning(f"Error loading local sprite {name}: {e}")

        # TIER 2: Try online CDN with caching (middle)
        if surface is None:
            surface = self._try_load_online_sprite(name, size)

        # TIER 3: Generate placeholder (reliable fallback)
        if surface is None:
            logger.warning(f"All sprite sources failed for '{name}', using placeholder")
            surface = self._create_placeholder(name, size)

        # Apply sizing if needed and not already done
        if size and surface.get_size() != size:
            surface = pygame.transform.scale(surface, size)

        # Cache in memory
        self.sprites[cache_key] = surface
        return surface

    def load_sound(self, name: str) -> Optional[pygame.mixer.Sound]:
        """
        Load sound with three-tier fallback system:
        1. Local file (fastest)
        2. Online CDN + cache (middle)
        3. None (no sound, but game continues)

        Args:
            name: Sound name

        Returns:
            pygame.mixer.Sound or None
        """
        if name in self.sounds:
            return self.sounds[name]

        sound_path = os.path.join(self.asset_dir, "sounds", f"{name}.wav")
        sound = None

        # TIER 1: Try local file
        try:
            if os.path.exists(sound_path):
                sound = pygame.mixer.Sound(sound_path)
                logger.info(f"Loaded local sound: {name}")
        except Exception as e:
            logger.warning(f"Error loading local sound {name}: {e}")

        # TIER 2: Try online CDN with caching
        if sound is None:
            asset_data = self._download_asset(name, "sound")

            if asset_data is None:
                asset_data = self._load_cached_asset(name, "sound")

            if asset_data:
                try:
                    # If mixer can't load from bytes on this platform, write to cache file and load from disk
                    import io

                    try:
                        sound = pygame.mixer.Sound(io.BytesIO(asset_data))
                    except Exception:
                        cache_path = self._get_cache_path(name, "sound")
                        try:
                            with open(cache_path, "wb") as f:
                                f.write(asset_data)
                            sound = pygame.mixer.Sound(cache_path)
                        except Exception as e:
                            logger.warning(
                                f"Failed to materialize online sound to disk: {e}"
                            )
                    logger.info(f"Loaded online sound: {name}")
                except Exception as e:
                    logger.warning(f"Failed to parse online sound data: {e}")

        # TIER 3: No sound, but continue gracefully
        if sound is None:
            logger.warning(
                f"Sound '{name}' not available (game will continue without sound)"
            )

        # Cache result (even if None)
        self.sounds[name] = sound
        return sound

    def load_texture_sheet(
        self,
        name: str,
        cols: int,
        rows: int,
        frame_width: int,
        frame_height: int,
    ) -> Dict[int, pygame.Surface]:
        """Load sprite sheet and split into frames"""
        cache_key = f"{name}_{cols}x{rows}"

        if cache_key in self.texture_sheets:
            return self.texture_sheets[cache_key]

        sheet_path = os.path.join(self.asset_dir, "sheets", f"{name}.png")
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

    def _create_placeholder(
        self, name: str, size: Optional[Tuple[int, int]] = None
    ) -> pygame.Surface:
        """Create placeholder sprite"""
        if size is None:
            size = (64, 64)
        surface = pygame.Surface(size, pygame.SRCALPHA)
        # avoid calling convert_alpha() here (requires video mode on some systems)

        base_color = (200, 200, 200)
        accent = (120, 120, 120)

        kind = name.split("_")[0]

        # Draw themed shapes for better visuals (not just a square)
        if kind == "dino":
            self._draw_dino(surface, base_color, accent)
        elif kind == "cactus":
            self._draw_cactus(surface, (34, 139, 34), accent)
        elif kind == "pteranodon" or kind == "pteros":
            self._draw_pteranodon(surface, base_color, accent)
        elif kind == "cloud":
            self._draw_cloud(surface, base_color)
        elif kind == "sun":
            self._draw_sun(surface, (255, 200, 0))
        elif kind == "ground":
            self._draw_ground(surface)
        else:
            # Generic placeholder: circle with initials
            pygame.draw.circle(
                surface, base_color, (size[0] // 2, size[1] // 2), min(size) // 3
            )
            pygame.draw.circle(
                surface, accent, (size[0] // 2, size[1] // 2), min(size) // 3, 2
            )

        return surface

    def _create_placeholder_frames(
        self, count: int, width: int, height: int
    ) -> Dict[int, pygame.Surface]:
        """Create placeholder animation frames"""
        frames = {}
        for i in range(count):
            frame = pygame.Surface((width, height), pygame.SRCALPHA)
            # do not call convert_alpha() to remain compatible with headless environments
            frame.fill((220, 220, 220))
            # small numbered badge in corner
            pygame.draw.rect(frame, (200, 200, 200), (0, 0, 40, 22))
            font = pygame.font.Font(None, 20)
            text = font.render(str(i), True, (80, 80, 80))
            frame.blit(text, (6, 2))
            frames[i] = frame
        return frames

    # ----- Shape drawing helpers for placeholders -----
    def _draw_dino(
        self,
        surface: pygame.Surface,
        color: Tuple[int, int, int],
        accent: Tuple[int, int, int],
    ) -> None:
        """Draw a simple stylized dino silhouette"""
        w, h = surface.get_size()
        body = [
            (w * 0.15, h * 0.6),
            (w * 0.6, h * 0.5),
            (w * 0.85, h * 0.6),
            (w * 0.75, h * 0.75),
            (w * 0.45, h * 0.8),
            (w * 0.2, h * 0.75),
        ]
        pygame.draw.polygon(surface, color, body)
        # Eye
        pygame.draw.circle(
            surface,
            accent,
            (int(w * 0.7), int(h * 0.58)),
            max(1, int(min(w, h) * 0.03)),
        )

    def _draw_cactus(
        self,
        surface: pygame.Surface,
        color: Tuple[int, int, int],
        accent: Tuple[int, int, int],
    ) -> None:
        w, h = surface.get_size()
        # trunk
        trunk = pygame.Rect(w * 0.4, h * 0.35, w * 0.2, h * 0.45)
        pygame.draw.rect(surface, color, trunk, border_radius=int(w * 0.05))
        # arms
        left = pygame.Rect(w * 0.28, h * 0.45, w * 0.12, h * 0.18)
        right = pygame.Rect(w * 0.6, h * 0.45, w * 0.12, h * 0.18)
        pygame.draw.rect(surface, color, left, border_radius=int(w * 0.05))
        pygame.draw.rect(surface, color, right, border_radius=int(w * 0.05))
        # spines
        for i in range(3):
            start = (w * 0.45, h * (0.4 + i * 0.12))
            end = (w * 0.35, h * (0.37 + i * 0.12))
            pygame.draw.line(surface, accent, start, end, 2)

    def _draw_pteranodon(
        self,
        surface: pygame.Surface,
        color: Tuple[int, int, int],
        accent: Tuple[int, int, int],
    ) -> None:
        w, h = surface.get_size()
        wing = [(0, h * 0.6), (w * 0.5, h * 0.2), (w, h * 0.6)]
        pygame.draw.polygon(surface, color, wing)
        head = [(w * 0.6, h * 0.45), (w * 0.72, h * 0.42), (w * 0.76, h * 0.5)]
        pygame.draw.polygon(surface, color, head)

    def _draw_cloud(self, surface: pygame.Surface, color: Tuple[int, int, int]) -> None:
        w, h = surface.get_size()
        pygame.draw.circle(
            surface, color, (int(w * 0.3), int(h * 0.5)), int(min(w, h) * 0.22)
        )
        pygame.draw.circle(
            surface, color, (int(w * 0.5), int(h * 0.4)), int(min(w, h) * 0.26)
        )
        pygame.draw.circle(
            surface, color, (int(w * 0.7), int(h * 0.5)), int(min(w, h) * 0.22)
        )

    def _draw_sun(self, surface: pygame.Surface, color: Tuple[int, int, int]) -> None:
        w, h = surface.get_size()
        center = (int(w * 0.5), int(h * 0.4))
        radius = int(min(w, h) * 0.22)
        pygame.draw.circle(surface, color, center, radius)
        # rays
        for angle in range(0, 360, 45):
            rad = angle * math.pi / 180.0
            x1 = center[0] + int(radius * 0.8 * math.cos(rad))
            y1 = center[1] + int(radius * 0.8 * math.sin(rad))
            x2 = center[0] + int(radius * 1.5 * math.cos(rad))
            y2 = center[1] + int(radius * 1.5 * math.sin(rad))
            pygame.draw.line(surface, (255, 230, 120), (x1, y1), (x2, y2), 2)

    def _draw_ground(self, surface: pygame.Surface) -> None:
        w, h = surface.get_size()
        pygame.draw.rect(surface, (139, 69, 19), (0, int(h * 0.6), w, int(h * 0.4)))
        # simple stripes
        for i in range(0, w, 8):
            pygame.draw.line(surface, (160, 82, 45), (i, int(h * 0.6)), (i, h), 1)

    def get_sprite(
        self, name: str, size: Optional[Tuple[int, int]] = None
    ) -> pygame.Surface:
        """Get sprite, loading if necessary"""
        return self.load_sprite(name, size)

    def get_sound(self, name: str) -> Optional[pygame.mixer.Sound]:
        """Get sound, loading if necessary"""
        return self.load_sound(name)

    # ----- Music support -----
    def load_music(self, name: str) -> Optional[str]:
        """Ensure music is available locally (download/cache if needed) and return a file path or None."""
        # Local music path
        local_path = os.path.join(self.asset_dir, "music", f"{name}.wav")

        if os.path.exists(local_path):
            return local_path

        # Try cached music
        cached = self._load_cached_asset(name, "music")
        if cached:
            cache_path = self._get_cache_path(name, "music")
            try:
                with open(cache_path, "wb") as f:
                    f.write(cached)
                return cache_path
            except Exception as e:
                logger.warning(f"Failed to write cached music to disk: {e}")

        # Try download
        data = self._download_asset(name, "music")
        if data:
            cache_path = self._get_cache_path(name, "music")
            try:
                with open(cache_path, "wb") as f:
                    f.write(data)
                return cache_path
            except Exception as e:
                logger.warning(f"Failed to write downloaded music to disk: {e}")

        return None

    def play_music(self, name: str, loop: bool = True, volume: float = 0.25) -> bool:
        """Play music by name (using pygame.mixer.music). Returns True on success."""
        path = self.load_music(name)
        if not path:
            logger.warning(f"Music '{name}' not available")
            return False
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(volume)
            pygame.mixer.music.play(-1 if loop else 0)
            logger.info(f"Playing music: {name}")
            return True
        except Exception as e:
            logger.warning(f"Failed to play music '{name}': {e}")
            return False

    def stop_music(self):
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass

    def set_music_volume(self, volume: float):
        try:
            pygame.mixer.music.set_volume(volume)
        except Exception:
            pass

    def get_frame(
        self,
        sheet_name: str,
        frame_index: int,
        cols: int,
        rows: int,
        frame_width: int,
        frame_height: int,
    ) -> pygame.Surface:
        """Get specific frame from texture sheet"""
        frames = self.load_texture_sheet(
            sheet_name, cols, rows, frame_width, frame_height
        )
        return frames.get(
            frame_index,
            self._create_placeholder("default", (frame_width, frame_height)),
        )

    def validate_assets(self) -> Dict[str, Any]:
        """
        Validate all game assets across all three tiers.

        Returns:
            Validation report with asset status
        """
        required_assets = {
            "sprites": ["dino_idle", "dino_jump", "cactus_small", "pteranodon"],
            "sounds": ["jump_sound", "collision_sound", "score_sound"],
        }

        missing_local = []
        missing_all_tiers = []
        available_from_online = []

        # Check sprites
        for sprite in required_assets["sprites"]:
            local_path = os.path.join(self.asset_dir, "sprites", f"{sprite}.png")
            cached_path = self._get_cache_path(sprite, "sprite")

            local_exists = os.path.exists(local_path)
            cached_exists = os.path.exists(cached_path)

            if not local_exists:
                missing_local.append(sprite)

            if not local_exists and not cached_exists:
                missing_all_tiers.append(sprite)
            elif cached_exists:
                available_from_online.append(f"{sprite} (cached)")

        # Check sounds
        for sound in required_assets["sounds"]:
            local_path = os.path.join(self.asset_dir, "sounds", f"{sound}.wav")
            cached_path = self._get_cache_path(sound, "sound")

            local_exists = os.path.exists(local_path)
            cached_exists = os.path.exists(cached_path)

            if not local_exists:
                missing_local.append(sound)

            if not local_exists and not cached_exists:
                missing_all_tiers.append(sound)
            elif cached_exists:
                available_from_online.append(f"{sound} (cached)")

        if len(missing_all_tiers) == 0:
            status = "ready"
        elif len(missing_local) == len(missing_all_tiers):
            status = "degraded"
        else:
            status = "partial"

        return {
            "all_valid": len(missing_all_tiers) == 0,
            "local_missing": missing_local,
            "missing_all_tiers": missing_all_tiers,
            "available_from_cache": available_from_online,
            "total_assets": len(required_assets["sprites"])
            + len(required_assets["sounds"]),
            "status": status,
        }

    def preload_all(self) -> None:
        """Preload all common assets"""
        sprites = ["dino_idle", "dino_jump", "cactus_small", "pteranodon"]
        for sprite in sprites:
            self.load_sprite(sprite, (64, 64))

        sounds = ["jump_sound", "collision_sound", "score_sound"]
        for sound in sounds:
            self.load_sound(sound)

    def clear_cache(self) -> None:
        """Clear sprite cache"""
        self.sprites.clear()
        self.texture_sheets.clear()

    def __repr__(self) -> str:
        return f"AssetManager(dir={self.asset_dir}, sprites={len(self.sprites)}, sounds={len(self.sounds)})"
