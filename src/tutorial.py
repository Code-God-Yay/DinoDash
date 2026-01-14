# ============================================
# Tutorial Module - Dino Runner v2.0
# ============================================

from typing import Callable

import pygame


class TutorialManager:
    """Manages in-game tutorial"""

    def __init__(self, screen_width: int, screen_height: int):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.shown = False
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 24)

    def show_tutorial(self, surface: pygame.Surface) -> None:
        """Display tutorial screen"""
        self.shown = True
        surface.fill((245, 245, 245))

        # Title
        title = self.font_large.render(
            "🎮 HOW TO PLAY - DINO RUNNER", True, (10, 14, 39)
        )
        surface.blit(title, ((self.screen_width - title.get_width()) // 2, 40))

        # Instructions
        y = 150
        line_height = 60

        instructions = [
            ("JUMP", "Press SPACE or UP ARROW to jump over obstacles"),
            ("AVOID", "Dodge cacti 🌵 and pterodactyls 🦅"),
            ("SCORE", "Stay alive and dodge to earn points"),
            ("MODES", "Try different difficulty levels"),
            ("LEADERBOARD", "Compete with other players worldwide"),
            ("ENDLESS", "Survive increasingly difficult waves"),
        ]

        colors = {
            "JUMP": (0, 212, 255),
            "AVOID": (255, 107, 53),
            "SCORE": (100, 200, 100),
            "MODES": (255, 150, 0),
            "LEADERBOARD": (255, 0, 100),
            "ENDLESS": (200, 100, 255),
        }

        for label, description in instructions:
            # Label
            label_surface = self.font_medium.render(
                label, True, colors.get(label, (255, 255, 255))
            )
            surface.blit(label_surface, (100, y))

            # Description
            desc_surface = self.font_small.render(description, True, (100, 100, 100))
            surface.blit(desc_surface, (350, y + 5))

            y += line_height

        # Footer
        footer = self.font_small.render(
            "Press SPACE to start playing!", True, (0, 212, 255)
        )
        surface.blit(
            footer,
            ((self.screen_width - footer.get_width()) // 2, self.screen_height - 80),
        )

        # Difficulty info
        difficulty_text = self.font_small.render(
            "Tip: Start with 'Easy' mode if you're new!", True, (255, 150, 0)
        )
        surface.blit(
            difficulty_text,
            (
                (self.screen_width - difficulty_text.get_width()) // 2,
                self.screen_height - 40,
            ),
        )

    def draw_quick_tips(self, surface: pygame.Surface) -> None:
        """Draw quick tips during gameplay"""
        tips = [
            "🦖 Jump early!",
            "📈 Higher difficulty = More points",
            "⚡ Endless mode: Speed increases over time",
            "🏆 Get on the leaderboard!",
            "🎯 Perfect dodges = Bonus points",
        ]

        # Just show one random tip in corner
        import random

        tip = random.choice(tips)

        tip_surface = self.font_small.render(tip, True, (255, 200, 0))
        surface.blit(tip_surface, (self.screen_width - 300, self.screen_height - 40))

    def __repr__(self) -> str:
        return f"TutorialManager(shown={self.shown})"
