"""Heads-Up Display (HUD) for displaying live score, high score, and Nitro status."""

import pygame

import config


class HUD:
    """Renders the score, high score, Nitro, and difficulty panels during gameplay."""

    def __init__(self, score_manager, nitro=None, difficulty=None):
        self.score_manager = score_manager
        self.nitro = nitro
        self.difficulty = difficulty

        self.label_font = pygame.font.SysFont("arial", 15, bold=True)
        self.value_font = pygame.font.SysFont("arial", 26, bold=True)
        self.status_font = pygame.font.SysFont("arial", 14, bold=True)

        # Positioned in the left grass margin below the Back to Main Menu button
        self.panel_rect = pygame.Rect(24, 84, 200, 118)
        self.nitro_panel_rect = pygame.Rect(24, 216, 200, 84)
        self.difficulty_panel_rect = pygame.Rect(24, 314, 200, 68)

    def _get_nitro_color(self):
        """Return the accent color matching the current Nitro state."""
        if self.nitro.is_active:
            return config.NITRO_ACTIVE_COLOR
        if self.nitro.is_cooling_down:
            return config.NITRO_COOLDOWN_COLOR
        return config.NITRO_READY_COLOR

    def draw(self, surface):
        """Draw the score panel, Nitro status bar, and difficulty level."""
        self._draw_score_panel(surface)
        if self.nitro is not None:
            self._draw_nitro_panel(surface)
        if self.difficulty is not None:
            self._draw_difficulty_panel(surface)

    def _draw_score_panel(self, surface):
        """Draw the current score and high score panel."""
        pygame.draw.rect(surface, config.BG_PANEL, self.panel_rect, border_radius=10)
        pygame.draw.rect(
            surface, config.ACCENT_CYAN, self.panel_rect, width=2, border_radius=10
        )

        score_label = self.label_font.render("SCORE", True, config.TEXT_MUTED)
        score_value = self.value_font.render(
            str(self.score_manager.score), True, config.TEXT_WHITE
        )

        high_label = self.label_font.render("HIGH SCORE", True, config.TEXT_MUTED)
        high_value = self.value_font.render(
            str(self.score_manager.high_score), True, config.ACCENT_AMBER
        )

        x = self.panel_rect.x + 16
        surface.blit(score_label, (x, self.panel_rect.y + 12))
        surface.blit(score_value, (x, self.panel_rect.y + 30))

        surface.blit(high_label, (x, self.panel_rect.y + 66))
        surface.blit(high_value, (x, self.panel_rect.y + 84))

    def _draw_nitro_panel(self, surface):
        """Draw the Nitro status label and progress bar."""
        status_color = self._get_nitro_color()
        border_color = (
            config.NITRO_ACTIVE_COLOR if self.nitro.is_active else config.BUTTON_BORDER
        )

        pygame.draw.rect(
            surface, config.BG_PANEL, self.nitro_panel_rect, border_radius=10
        )
        pygame.draw.rect(
            surface, border_color, self.nitro_panel_rect, width=2, border_radius=10
        )

        x = self.nitro_panel_rect.x + 16
        title_surface = self.label_font.render("NITRO", True, config.TEXT_MUTED)
        surface.blit(title_surface, (x, self.nitro_panel_rect.y + 10))

        status_surface = self.status_font.render(
            self.nitro.status_text, True, status_color
        )
        surface.blit(status_surface, (x, self.nitro_panel_rect.y + 30))

        # Status bar track and proportional fill
        bar_x = x
        bar_y = self.nitro_panel_rect.y + 54
        bar_w = self.nitro_panel_rect.width - 32
        bar_h = 14
        pygame.draw.rect(
            surface, config.BG_DARK, (bar_x, bar_y, bar_w, bar_h), border_radius=6
        )

        fill_w = int(bar_w * self.nitro.progress)
        if fill_w > 0:
            pygame.draw.rect(
                surface, status_color, (bar_x, bar_y, fill_w, bar_h), border_radius=6
            )

    def _draw_difficulty_panel(self, surface):
        """Draw the current difficulty level panel."""
        level = self.difficulty.level
        level_color = config.DIFFICULTY_COLORS.get(level, config.TEXT_WHITE)

        pygame.draw.rect(
            surface, config.BG_PANEL, self.difficulty_panel_rect, border_radius=10
        )
        pygame.draw.rect(
            surface,
            config.BUTTON_BORDER,
            self.difficulty_panel_rect,
            width=2,
            border_radius=10,
        )

        x = self.difficulty_panel_rect.x + 16
        label_surface = self.label_font.render("DIFFICULTY", True, config.TEXT_MUTED)
        value_surface = self.value_font.render(level.upper(), True, level_color)

        surface.blit(label_surface, (x, self.difficulty_panel_rect.y + 10))
        surface.blit(value_surface, (x, self.difficulty_panel_rect.y + 30))
