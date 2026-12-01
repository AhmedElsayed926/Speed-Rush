"""Tests for the Nitro Boost system, speed multipliers, HUD, and Restart."""

import unittest

import pygame

import config
from core.game import Game
from entities.enemy import Enemy
from entities.road import Road
from systems.nitro import NitroSystem


class TestNitroSystem(unittest.TestCase):
    """Verify Nitro activation, duration, cooldown, speed boost, and guards."""

    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_nitro_activation_duration_and_cooldown(self):
        nitro = NitroSystem(duration=3.0, cooldown=5.0, speed_multiplier=1.65)
        self.assertTrue(nitro.is_ready)
        self.assertEqual(nitro.speed_factor, 1.0)

        # Activate Nitro
        self.assertTrue(nitro.activate())
        self.assertTrue(nitro.is_active)
        self.assertEqual(nitro.speed_factor, 1.65)
        # Cannot re-activate while active
        self.assertFalse(nitro.activate())

        # Advance 2.5 seconds -> still active
        nitro.update(2.5)
        self.assertTrue(nitro.is_active)
        self.assertAlmostEqual(nitro.timer, 0.5)

        # Advance remaining 0.5 seconds -> enters 5.0s cooldown
        nitro.update(0.5)
        self.assertTrue(nitro.is_cooling_down)
        self.assertEqual(nitro.speed_factor, 1.0)
        self.assertAlmostEqual(nitro.timer, 5.0)
        # Cannot activate during cooldown
        self.assertFalse(nitro.activate())

        # Advance 5.0 seconds -> returns to Ready
        nitro.update(5.0)
        self.assertTrue(nitro.is_ready)
        self.assertEqual(nitro.timer, 0.0)
        self.assertTrue(nitro.activate())

    def test_road_and_enemy_speeds_increase_during_nitro_and_return_to_normal(self):
        app = Game()
        app.state_manager.change_state(config.STATE_RACING)
        gs = app.state_manager.current_screen

        # Baseline normal-speed deltas
        normal_road = Road(config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
        normal_enemy = Enemy(normal_road, lane=0)
        normal_road.update(0.1, speed_multiplier=1.0)
        normal_enemy.update(0.1, speed_multiplier=1.0)
        normal_road_delta = normal_road.scroll_offset
        normal_enemy_delta = normal_enemy.y - (-normal_enemy.height)

        # Activate Nitro via SPACE key
        space_evt = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE})
        gs.handle_event(space_evt)
        self.assertTrue(gs.nitro.is_active)

        boosted_enemy = Enemy(gs.road, lane=0)
        gs.enemies.append(boosted_enemy)
        start_y = boosted_enemy.y
        gs.update(0.1)

        boosted_road_delta = gs.road.scroll_offset
        boosted_enemy_delta = boosted_enemy.y - start_y

        self.assertAlmostEqual(
            boosted_road_delta, normal_road_delta * config.NITRO_SPEED_MULTIPLIER
        )
        self.assertAlmostEqual(
            boosted_enemy_delta, normal_enemy_delta * config.NITRO_SPEED_MULTIPLIER
        )

        # Draw active Nitro HUD & flames
        gs.draw(app.screen)

        # Expire Nitro (remaining 2.9s) -> speed returns to normal
        gs.nitro.update(2.9)
        self.assertTrue(gs.nitro.is_cooling_down)

        gs.enemies.clear()
        post_enemy = Enemy(gs.road, lane=0)
        gs.enemies.append(post_enemy)
        post_start_y = post_enemy.y
        gs.update(0.1)
        self.assertAlmostEqual(post_enemy.y - post_start_y, normal_enemy_delta)
        gs.draw(app.screen)

    def test_nitro_blocked_on_game_over_and_reset_on_restart(self):
        app = Game()
        app.state_manager.change_state(config.STATE_RACING)
        gs = app.state_manager.current_screen

        # Trigger collision -> Game Over
        crash_enemy = Enemy(gs.road, lane=1)
        crash_enemy.rect.center = gs.player.rect.center
        crash_enemy.y = float(crash_enemy.rect.y)
        gs.enemies.append(crash_enemy)
        gs.update(1 / 60)

        self.assertTrue(gs.is_game_over)
        self.assertEqual(app.state_manager.current_state_name, config.STATE_GAME_OVER)

        # Pressing SPACE during Game Over (on GameOverScreen or directly on GameScreen)
        space_evt = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE})
        app.state_manager.handle_event(space_evt)
        gs.handle_event(space_evt)
        self.assertTrue(gs.nitro.is_ready)
        self.assertFalse(gs.nitro.is_active)

        # Activate Nitro, put it into cooldown, then Restart -> Nitro resets to Ready
        gs.is_game_over = False
        gs.nitro.activate()
        gs.nitro.update(3.5)
        self.assertTrue(gs.nitro.is_cooling_down)

        app.state_manager.change_state(config.STATE_GAME_OVER)
        restart_btn = app.state_manager.current_screen.buttons[0]
        click_evt = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, {"pos": restart_btn.rect.center, "button": 1}
        )
        app.state_manager.handle_event(click_evt)

        self.assertEqual(app.state_manager.current_state_name, config.STATE_RACING)
        self.assertTrue(gs.nitro.is_ready)
        self.assertEqual(gs.nitro.timer, 0.0)


if __name__ == "__main__":
    unittest.main()
