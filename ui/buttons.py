"""Reusable UI button component using Pygame drawing primitives."""

import pygame

import config


class Button:
    """Interactive rectangular button supporting mouse hover and click actions."""

    def __init__(
        self,
        rect,
        text,
        font,
        action=None,
        base_color=config.BUTTON_BG,
        hover_color=config.BUTTON_HOVER,
        border_color=config.BUTTON_BORDER,
        accent_color=config.ACCENT_CYAN,
        text_color=config.TEXT_WHITE,
    ):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.action = action

        self.base_color = base_color
        self.hover_color = hover_color
        self.border_color = border_color
        self.accent_color = accent_color
        self.text_color = text_color

        self.is_hovered = False

    def update(self, mouse_pos):
        """Update hover state based on the current mouse cursor position."""
        self.is_hovered = self.rect.collidepoint(mouse_pos)

    def handle_event(self, event):
        """Trigger the button action on left mouse click inside the button bounds."""
        if (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        ):
            if self.action is not None:
                self.action()
            return True
        return False

    def draw(self, surface):
        """Draw the button background, border, accent bar, and centered label."""
        bg_color = self.hover_color if self.is_hovered else self.base_color
        border_color = self.accent_color if self.is_hovered else self.border_color

        # Button body and border
        pygame.draw.rect(surface, bg_color, self.rect, border_radius=10)
        pygame.draw.rect(surface, border_color, self.rect, width=2, border_radius=10)

        # Left arcade accent strip
        strip_rect = pygame.Rect(
            self.rect.x + 6,
            self.rect.y + 8,
            5,
            self.rect.height - 16,
        )
        pygame.draw.rect(surface, self.accent_color, strip_rect, border_radius=3)

        # Centered label
        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)
