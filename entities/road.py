"""Top-down 2D racing road entity with scrolling lane markings and curbs."""

import pygame

import config


class Road:
    """Renders a centered multi-lane racing road with scrolling lane markings."""

    def __init__(
        self,
        screen_width=config.SCREEN_WIDTH,
        screen_height=config.SCREEN_HEIGHT,
        lanes=config.ROAD_LANES,
        scroll_speed=config.ROAD_SCROLL_SPEED,
    ):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.lanes = lanes
        self.scroll_speed = scroll_speed

        # Responsive road geometry centered horizontally on screen
        self.road_width = int(self.screen_width * config.ROAD_WIDTH_RATIO)
        if self.road_width % 2 != self.screen_width % 2:
            self.road_width -= 1
        self.road_left = (self.screen_width - self.road_width) // 2
        self.road_right = self.road_left + self.road_width
        self.lane_width = self.road_width / self.lanes
        self.shoulder_width = config.ROAD_SHOULDER_WIDTH

        # Dash and curb pattern dimensions
        self.dash_length = config.ROAD_DASH_LENGTH
        self.dash_gap = config.ROAD_DASH_GAP
        self.dash_period = self.dash_length + self.dash_gap
        self.dash_width = 6

        self.curb_length = config.ROAD_CURB_LENGTH
        self.curb_period = self.curb_length * 2

        # Scroll offsets updated each frame using delta time (dt)
        self.scroll_offset = 0.0
        self.curb_offset = 0.0

    def update(self, dt, speed_multiplier=1.0):
        """Advance vertical scroll offsets based on elapsed frame time `dt`."""
        distance = self.scroll_speed * speed_multiplier * dt
        self.scroll_offset = (self.scroll_offset + distance) % self.dash_period
        self.curb_offset = (self.curb_offset + distance) % self.curb_period

    def draw(self, surface):
        """Draw grass background, racing curbs, asphalt road, boundaries, and lanes."""
        self._draw_grass(surface)
        self._draw_curbs(surface)
        self._draw_asphalt_and_boundaries(surface)
        self._draw_lane_markings(surface)

    def _draw_grass(self, surface):
        """Fill the background with grass and subtle scrolling terrain bands."""
        surface.fill(config.GRASS_GREEN)

        band_height = self.curb_length
        y = -self.curb_period + self.curb_offset
        while y < self.screen_height:
            pygame.draw.rect(
                surface,
                config.GRASS_STRIPE,
                (0, int(y), self.screen_width, band_height),
            )
            y += self.curb_period

    def _draw_curbs(self, surface):
        """Draw alternating red and white curbs along both road edges."""
        left_curb_x = self.road_left - self.shoulder_width
        right_curb_x = self.road_right

        y = -self.curb_period + self.curb_offset
        while y < self.screen_height:
            # Red curb segment
            for curb_x in (left_curb_x, right_curb_x):
                pygame.draw.rect(
                    surface,
                    config.CURB_RED,
                    (curb_x, int(y), self.shoulder_width, self.curb_length),
                )
                # White curb segment directly below
                pygame.draw.rect(
                    surface,
                    config.CURB_WHITE,
                    (
                        curb_x,
                        int(y + self.curb_length),
                        self.shoulder_width,
                        self.curb_length,
                    ),
                )
            y += self.curb_period

    def _draw_asphalt_and_boundaries(self, surface):
        """Draw the main asphalt surface and solid outer boundary lines."""
        road_rect = pygame.Rect(
            self.road_left, 0, self.road_width, self.screen_height
        )
        pygame.draw.rect(surface, config.ROAD_ASPHALT, road_rect)

        boundary_width = 4
        pygame.draw.line(
            surface,
            config.ROAD_BOUNDARY,
            (self.road_left, 0),
            (self.road_left, self.screen_height),
            boundary_width,
        )
        pygame.draw.line(
            surface,
            config.ROAD_BOUNDARY,
            (self.road_right, 0),
            (self.road_right, self.screen_height),
            boundary_width,
        )

    def _draw_lane_markings(self, surface):
        """Draw scrolling dashed lane dividers between each lane."""
        for lane_index in range(1, self.lanes):
            divider_x = int(self.road_left + lane_index * self.lane_width)
            dash_x = divider_x - self.dash_width // 2

            y = -self.dash_period + self.scroll_offset
            while y < self.screen_height:
                dash_rect = pygame.Rect(
                    dash_x, int(y), self.dash_width, self.dash_length
                )
                pygame.draw.rect(surface, config.LANE_MARKING, dash_rect)
                y += self.dash_period
