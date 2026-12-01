"""Racing Mode screen for Speed Rush."""

import random

import pygame

import config
from entities.enemy import Enemy
from entities.player import Player
from entities.road import Road
from systems.collision import has_collision
from systems.difficulty import DifficultyManager
from systems.nitro import NitroSystem
from systems.scoring import ScoreManager
from ui.buttons import Button
from ui.hud import HUD


class GameScreen:
    """Displays the scrolling road, player car, enemy traffic, HUD, and navigation."""

    def __init__(self, state_manager, score_manager=None):
        self.state_manager = state_manager
        self.score_manager = score_manager if score_manager is not None else ScoreManager()
        self.nitro = NitroSystem()
        self.difficulty = DifficultyManager()
        self.hud = HUD(self.score_manager, nitro=self.nitro, difficulty=self.difficulty)
        self.road = Road(config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
        self.player = Player(self.road)

        self.enemies = []
        self.spawn_timer = 0.0
        self.is_game_over = False

        self.button_font = pygame.font.SysFont("arial", 18, bold=True)

        # Place navigation buttons in the side grass areas so the road stays clear
        self.buttons = [
            Button(
                rect=(24, 24, 200, 44),
                text="Back to Main Menu",
                font=self.button_font,
                action=lambda: self.state_manager.change_state(config.STATE_MAIN_MENU),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(config.SCREEN_WIDTH - 224, 24, 200, 44),
                text="Graphics Lab",
                font=self.button_font,
                action=lambda: self.state_manager.change_state(
                    config.STATE_GRAPHICS_LAB
                ),
                accent_color=config.ACCENT_AMBER,
            ),
        ]

    def reset_game(self):
        """Reset player, enemies, spawn timer, score, nitro, difficulty, and flag."""
        self.player.reset_position()
        self.enemies.clear()
        self.spawn_timer = 0.0
        self.is_game_over = False
        self.score_manager.reset()
        self.nitro.reset()
        self.difficulty.reset()

    def on_enter(self):
        """Start a fresh racing session whenever entering Racing Mode."""
        self.reset_game()

    def handle_event(self, event):
        """Handle ESC shortcut, SPACE nitro activation, and button clicks."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state_manager.change_state(config.STATE_MAIN_MENU)
                return
            if event.key == pygame.K_SPACE and not self.is_game_over:
                self.nitro.activate()
                return

        for button in self.buttons:
            if button.handle_event(event):
                break

    def _get_available_spawn_lanes(self):
        """Return lane indices that have enough vertical clearance near the top."""
        clearance_y = self.difficulty.min_spawn_gap
        blocked_lanes = {
            enemy.lane for enemy in self.enemies if enemy.rect.top < clearance_y
        }
        return [lane for lane in range(self.road.lanes) if lane not in blocked_lanes]

    def _try_spawn_enemy(self):
        """Spawn one enemy car in a safe random lane if a lane is clear."""
        available_lanes = self._get_available_spawn_lanes()
        if not available_lanes:
            return False

        chosen_lane = random.choice(available_lanes)
        self.enemies.append(
            Enemy(self.road, lane=chosen_lane, speed=self.difficulty.enemy_speed)
        )
        return True

    def update(self, dt):
        """Update road, player, nitro, difficulty, enemies, and check collisions."""
        if self.is_game_over:
            return

        self.difficulty.update(self.score_manager.score)
        self.nitro.update(dt)
        speed_factor = self.nitro.speed_factor

        self.road.update(dt, speed_multiplier=speed_factor)
        self.player.update(dt)

        # Controlled enemy spawning using dynamic spawn interval
        spawn_interval = self.difficulty.spawn_interval
        self.spawn_timer += dt
        if self.spawn_timer >= spawn_interval:
            if self._try_spawn_enemy():
                self.spawn_timer -= spawn_interval
            else:
                # Cap timer so we retry cleanly on the next frame without burst spawning
                self.spawn_timer = spawn_interval

        for enemy in self.enemies:
            enemy.update(dt, speed_multiplier=speed_factor)

        # Stop gameplay and transition to Game Over on the first collision
        if has_collision(self.player, self.enemies):
            self.is_game_over = True
            self.state_manager.change_state(config.STATE_GAME_OVER)
            return

        # Award points once per enemy that has safely passed the player
        self.score_manager.update_from_enemies(self.player, self.enemies)

        # Remove enemies that have completely left the bottom of the screen
        self.enemies = [enemy for enemy in self.enemies if not enemy.is_off_screen()]

        mouse_pos = pygame.mouse.get_pos()
        for button in self.buttons:
            button.update(mouse_pos)

    def _draw_nitro_flames(self, surface):
        """Draw twin exhaust flames behind the player car while Nitro is active."""
        px = self.player.rect.x
        py = self.player.rect.bottom
        pw = self.player.width

        for offset_x in (px + 13, px + pw - 13):
            flame_points = [
                (offset_x - 5, py - 2),
                (offset_x + 5, py - 2),
                (offset_x, py + 20),
            ]
            pygame.draw.polygon(surface, config.NITRO_ACTIVE_COLOR, flame_points)

    def draw(self, surface):
        """Render the road, enemy cars, player car, HUD, and overlay buttons."""
        self.road.draw(surface)

        for enemy in self.enemies:
            enemy.draw(surface)

        if self.nitro.is_active:
            self._draw_nitro_flames(surface)

        self.player.draw(surface)
        self.hud.draw(surface)

        for button in self.buttons:
            button.draw(surface)
