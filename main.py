#!/usr/bin/env python3
# ============================================
# DINO RUNNER v2.0 - Main Entry Point
# ============================================
# Professional multi-platform dinosaur runner game
# Features: Multiple difficulties, texture sheets, leaderboards, monetization

import pygame
import sys
import argparse
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src import (
    GameManager,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    WINDOW_CAPTION,
    TARGET_FPS
)
from src.debug_console import init_debug, get_debug

class Game:
    """Main game loop"""
    
    def __init__(self, debug_mode: bool = False):
        # Initialize Pygame
        pygame.init()
        pygame.mixer.init()
        
        # Initialize debug console if enabled
        self.debug_mode = debug_mode
        if debug_mode:
            init_debug(enable_file_logging=True)
            get_debug().log("Debug mode enabled")
        
        # Create display
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(WINDOW_CAPTION)
        
        # Create game manager
        self.game_manager = GameManager(WINDOW_WIDTH, WINDOW_HEIGHT)
        
        # Game loop state
        self.running = True
        self.clock = pygame.time.Clock()
    
    def handle_events(self):
        """Handle input events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                # Toggle debug console with 'd' key
                elif event.key == pygame.K_d and self.debug_mode:
                    get_debug().toggle()
    
    def update(self):
        """Update game state"""
        keys = pygame.key.get_pressed()
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()[0]
        
        dt = self.clock.get_time() / 1000.0
        self.game_manager.update(dt, keys, mouse_pos, mouse_pressed)
    
    def draw(self):
        """Draw frame"""
        self.game_manager.draw(self.screen)
        
        # Draw debug console overlay if enabled
        if self.debug_mode:
            debug = get_debug()
            debug.update_fps()
            if debug.enabled:
                self._draw_debug_overlay()
        
        pygame.display.flip()
    
    def _draw_debug_overlay(self):
        """Draw debug console overlay on screen."""
        debug = get_debug()
        font = pygame.font.SysFont('monospace', 12)
        lines = debug.get_debug_lines()
        
        y_offset = 10
        for line in lines:
            surf = font.render(line, True, (255, 255, 0))  # Yellow text
            self.screen.blit(surf, (10, y_offset))
            y_offset += 15
    
    def run(self):
        """Run main game loop"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(TARGET_FPS)
        
        # Cleanup
        self.game_manager.save_high_score()
        pygame.quit()
        sys.exit()

def main():
    """Entry point"""
    parser = argparse.ArgumentParser(description="Dino Runner Game")
    parser.add_argument('--debug', action='store_true', help='Enable debug console (press d to toggle)')
    args = parser.parse_args()
    
    try:
        game = Game(debug_mode=args.debug)
        game.run()
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        if args.debug:
            get_debug().exception(e)
            get_debug().close()
        sys.exit(1)

if __name__ == "__main__":
    main()
