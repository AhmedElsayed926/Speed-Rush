"""Game Over screen for Speed Rush."""

import pygame

import config
from systems.scoring import ScoreManager
from ui.buttons import Button


class GameOverScreen:
    """Displays the Game Over banner, final/high scores, and navigation buttons."""

    def __init__(self, state_manager, score_manager=None):
        self.state_manager = state_manager
        self.score_manager = (
            score_manager if score_manager is not None else ScoreManager()
        )

        self.title_font = pygame.font.SysFont("arial", 56, bold=True)
        self.subtitle_font = pygame.font.SysFont("arial", 19)
        self.score_font = pygame.font.SysFont("arial", 24, bold=True)
        self.button_font = pygame.font.SysFont("arial", 22, bold=True)

        button_width = 280
        button_height = 54
        center_x = (config.SCREEN_WIDTH - button_width) // 2

        self.buttons = [
            Button(
                rect=(center_x, 354, button_width, button_height),
                text="Restart",
                font=self.button_font,
                action=lambda: self.state_manager.change_state(config.STATE_RACING),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(center_x, 424, button_width, button_height),
                text="Main Menu",
                font=self.button_font,
                action=lambda: self.state_manager.change_state(config.STATE_MAIN_MENU),
                accent_color=config.ACCENT_AMBER,
            ),
        ]

    def handle_event(self, event):
        """Handle ESC shortcut and button clicks."""
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.state_manager.change_state(config.STATE_MAIN_MENU)
            return

        for button in self.buttons:
            if button.handle_event(event):
                break

    def update(self, dt):
        """Update button hover states."""
        mouse_pos = pygame.mouse.get_pos()
        for button in self.buttons:
            button.update(mouse_pos)

    def draw(self, surface):
        """Render the Game Over banner, score summary, and action buttons."""
        surface.fill(config.BG_DARK)

        # Subtle background grid matching the arcade theme
        grid_step = 48
        for x in range(0, config.SCREEN_WIDTH, grid_step):
            pygame.draw.line(
                surface, config.GRID_LINE, (x, 0), (x, config.SCREEN_HEIGHT), 1
            )
        for y in range(0, config.SCREEN_HEIGHT, grid_step):
            pygame.draw.line(
                surface, config.GRID_LINE, (0, y), (config.SCREEN_WIDTH, y), 1
            )

        center_x = config.SCREEN_WIDTH // 2

        # Title panel
        panel_width = 520
        panel_rect = pygame.Rect((config.SCREEN_WIDTH - panel_width) // 2, 85, panel_width, 125)
        pygame.draw.rect(surface, config.BG_PANEL, panel_rect, border_radius=14)
        pygame.draw.rect(
            surface, config.ACCENT_RED, panel_rect, width=2, border_radius=14
        )

        shadow_surface = self.title_font.render("GAME OVER", True, config.ACCENT_RED)
        shadow_rect = shadow_surface.get_rect(center=(center_x + 3, 132 + 3))
        surface.blit(shadow_surface, shadow_rect)

        title_surface = self.title_font.render("GAME OVER", True, config.TEXT_WHITE)
        title_rect = title_surface.get_rect(center=(center_x, 132))
        surface.blit(title_surface, title_rect)

        subtitle_surface = self.subtitle_font.render(
            "You crashed into oncoming traffic!", True, config.TEXT_MUTED
        )
        subtitle_rect = subtitle_surface.get_rect(center=(center_x, 180))
        surface.blit(subtitle_surface, subtitle_rect)

        # Score summary card
        score_panel = pygame.Rect((config.SCREEN_WIDTH - 360) // 2, 230, 360, 96)
        pygame.draw.rect(surface, config.BG_PANEL, score_panel, border_radius=12)
        pygame.draw.rect(
            surface, config.ACCENT_CYAN, score_panel, width=2, border_radius=12
        )

        final_score_surf = self.score_font.render(
            f"FINAL SCORE: {self.score_manager.score}", True, config.TEXT_WHITE
        )
        final_score_rect = final_score_surf.get_rect(center=(center_x, 260))
        surface.blit(final_score_surf, final_score_rect)

        high_score_surf = self.score_font.render(
            f"HIGH SCORE: {self.score_manager.high_score}", True, config.ACCENT_AMBER
        )
        high_score_rect = high_score_surf.get_rect(center=(center_x, 298))
        surface.blit(high_score_surf, high_score_rect)

        for button in self.buttons:
            button.draw(surface)
