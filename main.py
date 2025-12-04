#!/usr/bin/env python3
# ============================================
# DINO RUNNER v2.0 - Main Entry Point
# ============================================
# Professional multi-platform dinosaur runner game
# Features: Multiple difficulties, texture sheets, leaderboards, monetization

import pygame
import sys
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

class Game:
    """Main game loop"""
    
    def __init__(self):
        # Initialize Pygame
        pygame.init()
        pygame.mixer.init()
        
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
        pygame.display.flip()
    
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
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
