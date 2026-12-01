"""Top-down player racing car entity."""

import pygame

import config


class Player:
    """Represents the player's car with smooth horizontal movement inside the road."""

    def __init__(self, road):
        self.road = road
        self.width = config.PLAYER_WIDTH
        self.height = config.PLAYER_HEIGHT
        self.speed = config.PLAYER_SPEED

        # Horizontal movement bounds accounting for full car width and road padding
        self.min_x = self.road.road_left + config.PLAYER_ROAD_PADDING
        self.max_x = self.road.road_right - self.width - config.PLAYER_ROAD_PADDING

        self.x = 0.0
        self.y = float(
            self.road.screen_height - self.height - config.PLAYER_BOTTOM_MARGIN
        )
        self.rect = pygame.Rect(0, int(self.y), self.width, self.height)

        self.reset_position()

    def reset_position(self):
        """Place the car near the bottom-center of the road."""
        road_center_x = (self.road.road_left + self.road.road_right) / 2
        self.x = road_center_x - self.width / 2
        self.rect.x = int(round(self.x))
        self.rect.y = int(round(self.y))

    def update(self, dt, keys=None):
        """Read horizontal input and move smoothly while staying inside road bounds."""
        if keys is None:
            keys = pygame.key.get_pressed()

        move_left = keys[pygame.K_LEFT] or keys[pygame.K_a]
        move_right = keys[pygame.K_RIGHT] or keys[pygame.K_d]

        direction = 0
        if move_left:
            direction -= 1
        if move_right:
            direction += 1

        if direction != 0:
            self.x += direction * self.speed * dt
            # Clamp position so the entire car stays inside the road boundaries
            if self.x < self.min_x:
                self.x = float(self.min_x)
            elif self.x > self.max_x:
                self.x = float(self.max_x)

            self.rect.x = int(round(self.x))

    def draw(self, surface):
        """Draw the top-down racing car using Pygame primitives."""
        x = self.rect.x
        y = self.rect.y
        w = self.width
        h = self.height

        # Chassis sits slightly inset so wheels protrude cleanly within self.rect
        wheel_inset = 4
        body_x = x + wheel_inset
        body_w = w - wheel_inset * 2

        # 1. Four wheels (front-left, front-right, rear-left, rear-right)
        wheel_w = 7
        wheel_h = 18
        front_wheel_y = y + 14
        rear_wheel_y = y + h - 32
        wheel_positions = (
            (x, front_wheel_y),
            (x + w - wheel_w, front_wheel_y),
            (x, rear_wheel_y),
            (x + w - wheel_w, rear_wheel_y),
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
        pygame.draw.rect(
            surface, config.PLAYER_BODY_COLOR, body_rect, border_radius=10
        )

        # 3. Tapered front nose section
        nose_points = [
            (body_x + 6, y + 10),
            (body_x + body_w - 6, y + 10),
            (body_x + body_w - 10, y),
            (body_x + 10, y),
        ]
        pygame.draw.polygon(surface, config.PLAYER_BODY_SHADE, nose_points)

        # Center racing stripe along hood and roof
        stripe_w = 6
        stripe_x = x + (w - stripe_w) // 2
        pygame.draw.rect(
            surface,
            config.PLAYER_STRIPE_COLOR,
            (stripe_x, y + 3, stripe_w, h - 14),
            border_radius=2,
        )

        # 4. Cabin roof & windows (front windshield + rear window)
        front_windshield = [
            (body_x + 7, y + 26),
            (body_x + body_w - 7, y + 26),
            (body_x + body_w - 10, y + 42),
            (body_x + 10, y + 42),
        ]
        pygame.draw.polygon(surface, config.PLAYER_WINDOW_COLOR, front_windshield)

        roof_rect = pygame.Rect(body_x + 9, y + 42, body_w - 18, 18)
        pygame.draw.rect(
            surface, config.PLAYER_BODY_SHADE, roof_rect, border_radius=4
        )

        rear_window = [
            (body_x + 10, y + 60),
            (body_x + body_w - 10, y + 60),
            (body_x + body_w - 8, y + 72),
            (body_x + 8, y + 72),
        ]
        pygame.draw.polygon(surface, config.PLAYER_WINDOW_COLOR, rear_window)

        # 5. Rear spoiler / wing
        spoiler_rect = pygame.Rect(body_x - 1, y + h - 10, body_w + 2, 7)
        pygame.draw.rect(
            surface, config.PLAYER_TRIM_COLOR, spoiler_rect, border_radius=2
        )

        # 6. Headlights (front) and taillights (rear)
        pygame.draw.rect(
            surface,
            config.PLAYER_HEADLIGHT_COLOR,
            (body_x + 5, y + 4, 8, 5),
            border_radius=2,
        )
        pygame.draw.rect(
            surface,
            config.PLAYER_HEADLIGHT_COLOR,
            (body_x + body_w - 13, y + 4, 8, 5),
            border_radius=2,
        )

        pygame.draw.rect(
            surface,
            config.PLAYER_TAILLIGHT_COLOR,
            (body_x + 4, y + h - 14, 9, 4),
            border_radius=1,
        )
        pygame.draw.rect(
            surface,
            config.PLAYER_TAILLIGHT_COLOR,
            (body_x + body_w - 13, y + h - 14, 9, 4),
            border_radius=1,
        )
