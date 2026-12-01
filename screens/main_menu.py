"""Main Menu screen for Speed Rush."""

import pygame

import config
from ui.buttons import Button


class MainMenuScreen:
    """Modern arcade-style main menu with navigation buttons."""

    def __init__(self, state_manager, quit_callback):
        self.state_manager = state_manager
        self.quit_callback = quit_callback

        self.title_font = pygame.font.SysFont("arial", 64, bold=True)
        self.subtitle_font = pygame.font.SysFont("arial", 20)
        self.button_font = pygame.font.SysFont("arial", 24, bold=True)
        self.hint_font = pygame.font.SysFont("arial", 16)

        self.buttons = self._create_buttons()

    def _create_buttons(self):
        """Build the centered menu buttons."""
        button_width = 300
        button_height = 56
        center_x = (config.SCREEN_WIDTH - button_width) // 2
        start_y = 285
        spacing = 74

        return [
            Button(
                rect=(center_x, start_y, button_width, button_height),
                text="Start Racing",
                font=self.button_font,
                action=lambda: self.state_manager.change_state(config.STATE_RACING),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(center_x, start_y + spacing, button_width, button_height),
                text="Graphics Lab",
                font=self.button_font,
                action=lambda: self.state_manager.change_state(
                    config.STATE_GRAPHICS_LAB
                ),
                accent_color=config.ACCENT_AMBER,
            ),
            Button(
                rect=(center_x, start_y + spacing * 2, button_width, button_height),
                text="Exit",
                font=self.button_font,
                action=self.quit_callback,
                hover_color=config.EXIT_HOVER,
                accent_color=config.ACCENT_RED,
            ),
        ]

    def handle_event(self, event):
        """Forward mouse click events to menu buttons."""
        for button in self.buttons:
            if button.handle_event(event):
                break

    def update(self, dt):
        """Update button hover states using the current cursor position."""
        mouse_pos = pygame.mouse.get_pos()
        for button in self.buttons:
            button.update(mouse_pos)

    def draw(self, surface):
        """Render the arcade background, title banner, and menu buttons."""
        surface.fill(config.BG_DARK)
        self._draw_arcade_backdrop(surface)
        self._draw_title(surface)

        for button in self.buttons:
            button.draw(surface)

        hint_surface = self.hint_font.render(
            "Select an option to continue", True, config.TEXT_MUTED
        )
        hint_rect = hint_surface.get_rect(
            center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT - 40)
        )
        surface.blit(hint_surface, hint_rect)

    def _draw_arcade_backdrop(self, surface):
        """Draw a subtle geometric grid and racing stripe accents."""
        grid_step = 48
        for x in range(0, config.SCREEN_WIDTH, grid_step):
            pygame.draw.line(
                surface, config.GRID_LINE, (x, 0), (x, config.SCREEN_HEIGHT), 1
            )
        for y in range(0, config.SCREEN_HEIGHT, grid_step):
            pygame.draw.line(
                surface, config.GRID_LINE, (0, y), (config.SCREEN_WIDTH, y), 1
            )

        # Top and bottom neon-style accent bars
        pygame.draw.rect(surface, config.ACCENT_CYAN, (0, 0, config.SCREEN_WIDTH, 4))
        pygame.draw.rect(
            surface,
            config.ACCENT_RED,
            (0, config.SCREEN_HEIGHT - 4, config.SCREEN_WIDTH, 4),
        )

    def _draw_title(self, surface):
        """Draw the SPEED RUSH title card and subtitle."""
        panel_width = 560
        panel_height = 140
        panel_rect = pygame.Rect(
            (config.SCREEN_WIDTH - panel_width) // 2,
            75,
            panel_width,
            panel_height,
        )
        pygame.draw.rect(surface, config.BG_PANEL, panel_rect, border_radius=14)
        pygame.draw.rect(
            surface, config.ACCENT_CYAN, panel_rect, width=2, border_radius=14
        )

        # Title drop shadow + foreground text
        shadow_surface = self.title_font.render("SPEED RUSH", True, config.ACCENT_RED)
        shadow_rect = shadow_surface.get_rect(
            center=(config.SCREEN_WIDTH // 2 + 3, 128 + 3)
        )
        surface.blit(shadow_surface, shadow_rect)

        title_surface = self.title_font.render("SPEED RUSH", True, config.TEXT_WHITE)
        title_rect = title_surface.get_rect(center=(config.SCREEN_WIDTH // 2, 128))
        surface.blit(title_surface, title_rect)

        subtitle_surface = self.subtitle_font.render(
            "2D Computer Graphics Racing Game", True, config.TEXT_MUTED
        )
        subtitle_rect = subtitle_surface.get_rect(center=(config.SCREEN_WIDTH // 2, 182))
        surface.blit(subtitle_surface, subtitle_rect)
