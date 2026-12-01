"""Top-down enemy traffic car entity."""

import random

import pygame

import config


class Enemy:
    """Represents an oncoming enemy car moving downward in a road lane."""

    def __init__(
        self,
        road,
        lane=None,
        color_palette=None,
        speed=config.ENEMY_SPEED,
    ):
        self.road = road
        self.width = config.ENEMY_WIDTH
        self.height = config.ENEMY_HEIGHT
        self.speed = speed

        # Pick a random road lane if none was specified
        if lane is None:
            lane = random.randrange(self.road.lanes)
        self.lane = lane

        # Pick a distinct color palette so enemies stand out from the red player car
        if color_palette is None:
            color_palette = random.choice(config.ENEMY_COLOR_PALETTES)
        self.body_color, self.shade_color = color_palette

        # Center horizontally inside the chosen lane and keep within road boundaries
        lane_center_x = self.road.road_left + (self.lane + 0.5) * self.road.lane_width
        x = lane_center_x - self.width / 2
        min_x = self.road.road_left + config.PLAYER_ROAD_PADDING
        max_x = self.road.road_right - self.width - config.PLAYER_ROAD_PADDING
        self.x = max(float(min_x), min(float(max_x), x))

        # Spawn just above the top edge of the screen
        self.y = float(-self.height)
        self.rect = pygame.Rect(int(round(self.x)), int(round(self.y)), self.width, self.height)
        self.passed = False

    def update(self, dt, speed_multiplier=1.0):
        """Move the enemy car downward using delta time `dt`."""
        self.y += self.speed * speed_multiplier * dt
        self.rect.y = int(round(self.y))

    def is_off_screen(self):
        """Return True once the enemy car has completely left the bottom of the screen."""
        return self.rect.top >= self.road.screen_height

    def draw(self, surface):
        """Draw the oncoming top-down racing car using Pygame primitives."""
        x = self.rect.x
        y = self.rect.y
        w = self.width
        h = self.height

        wheel_inset = 4
        body_x = x + wheel_inset
        body_w = w - wheel_inset * 2

        # 1. Four wheels
        wheel_w = 7
        wheel_h = 18
        top_wheel_y = y + 14
        bottom_wheel_y = y + h - 32
        wheel_positions = (
            (x, top_wheel_y),
            (x + w - wheel_w, top_wheel_y),
            (x, bottom_wheel_y),
            (x + w - wheel_w, bottom_wheel_y),
        )
        for wx, wy in wheel_positions:
            pygame.draw.rect(
                surface,
                config.PLAYER_WHEEL_COLOR,
                (wx, wy, wheel_w, wheel_h),
                border_radius=3,
            )

        # 2. Main car body
        body_rect = pygame.Rect(body_x, y + 6, body_w, h - 12)
        pygame.draw.rect(surface, self.body_color, body_rect, border_radius=10)

        # 3. Tapered front nose facing downward toward the player
        nose_points = [
            (body_x + 6, y + h - 10),
            (body_x + body_w - 6, y + h - 10),
            (body_x + body_w - 10, y + h),
            (body_x + 10, y + h),
        ]
        pygame.draw.polygon(surface, self.shade_color, nose_points)

        # Center racing stripe
        stripe_w = 6
        stripe_x = x + (w - stripe_w) // 2
        pygame.draw.rect(
            surface,
            config.PLAYER_STRIPE_COLOR,
            (stripe_x, y + 11, stripe_w, h - 14),
            border_radius=2,
        )

        # 4. Rear window, roof panel, and front windshield (facing down)
        rear_window = [
            (body_x + 8, y + 20),
            (body_x + body_w - 8, y + 20),
            (body_x + body_w - 10, y + 32),
            (body_x + 10, y + 32),
        ]
        pygame.draw.polygon(surface, config.PLAYER_WINDOW_COLOR, rear_window)

        roof_rect = pygame.Rect(body_x + 9, y + 32, body_w - 18, 18)
        pygame.draw.rect(surface, self.shade_color, roof_rect, border_radius=4)

        front_windshield = [
            (body_x + 10, y + 50),
            (body_x + body_w - 10, y + 50),
            (body_x + body_w - 7, y + 66),
            (body_x + 7, y + 66),
        ]
        pygame.draw.polygon(surface, config.PLAYER_WINDOW_COLOR, front_windshield)

        # 5. Rear spoiler at the top edge
        spoiler_rect = pygame.Rect(body_x - 1, y + 3, body_w + 2, 7)
        pygame.draw.rect(
            surface, config.PLAYER_TRIM_COLOR, spoiler_rect, border_radius=2
        )

        # 6. Taillights (top) and headlights (bottom front)
        pygame.draw.rect(
            surface,
            config.PLAYER_TAILLIGHT_COLOR,
            (body_x + 4, y + 10, 9, 4),
            border_radius=1,
        )
        pygame.draw.rect(
            surface,
            config.PLAYER_TAILLIGHT_COLOR,
            (body_x + body_w - 13, y + 10, 9, 4),
            border_radius=1,
        )

        pygame.draw.rect(
            surface,
            config.PLAYER_HEADLIGHT_COLOR,
            (body_x + 5, y + h - 9, 8, 5),
            border_radius=2,
        )
        pygame.draw.rect(
            surface,
            config.PLAYER_HEADLIGHT_COLOR,
            (body_x + body_w - 13, y + h - 9, 8, 5),
            border_radius=2,
        )
