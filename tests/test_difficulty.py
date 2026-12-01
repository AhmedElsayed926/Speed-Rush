"""Tests for dynamic difficulty progression, Nitro interaction, and Restart."""

import unittest

import pygame

import config
from core.game import Game
from entities.enemy import Enemy
from systems.difficulty import DifficultyManager


class TestDifficultyProgression(unittest.TestCase):
    """Verify score thresholds, smooth scaling, Nitro interaction, and Restart."""

    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_difficulty_thresholds(self):
        dm = DifficultyManager()
        self.assertEqual(dm.level, "Easy")

        for score in (0, 20, 50):
            dm.update(score)
            self.assertEqual(dm.level, "Easy", f"Expected Easy at score {score}")

        for score in (60, 80, 100):
            dm.update(score)
            self.assertEqual(dm.level, "Medium", f"Expected Medium at score {score}")

        for score in (110, 150, 200):
            dm.update(score)
            self.assertEqual(dm.level, "Hard", f"Expected Hard at score {score}")

        for score in (210, 300, 500):
            dm.update(score)
            self.assertEqual(dm.level, "Extreme", f"Expected Extreme at score {score}")

    def test_enemy_speed_and_spawn_interval_scale_gradually(self):
        dm = DifficultyManager()
        prev_speed = dm.enemy_speed
        prev_interval = dm.spawn_interval

        for score in range(10, 260, 10):
            dm.update(score)
            self.assertGreater(dm.enemy_speed, prev_speed)
            self.assertLess(dm.spawn_interval, prev_interval)
            # Ensure no sudden large jump per 10 points
            self.assertLess(dm.enemy_speed - prev_speed, 10.0)
            self.assertLess(prev_interval - dm.spawn_interval, 0.05)
            prev_speed = dm.enemy_speed
            prev_interval = dm.spawn_interval

        # Capped at max_speed and min_spawn_interval above max_progress_score
        dm.update(1000)
        self.assertEqual(dm.enemy_speed, config.DIFFICULTY_MAX_ENEMY_SPEED)
        self.assertEqual(dm.spawn_interval, config.DIFFICULTY_MIN_SPAWN_INTERVAL)

    def test_difficulty_composes_with_nitro_and_resets_on_restart(self):
        app = Game()
        app.state_manager.change_state(config.STATE_RACING)
        gs = app.state_manager.current_screen

        # Set score to Hard tier (150 points)
        app.score_manager.score = 150
        gs.update(0.01)
        self.assertEqual(gs.difficulty.level, "Hard")
        hard_speed = gs.difficulty.enemy_speed
        self.assertGreater(hard_speed, config.ENEMY_SPEED)

        # Spawn an enemy at current difficulty speed and activate Nitro
        enemy = Enemy(gs.road, lane=0, speed=gs.difficulty.enemy_speed)
        gs.enemies.append(enemy)
        gs.nitro.activate()

        start_y = enemy.y
        gs.update(0.1)
        boosted_delta = enemy.y - start_y
        expected_boosted_delta = hard_speed * config.NITRO_SPEED_MULTIPLIER * 0.1
        self.assertAlmostEqual(boosted_delta, expected_boosted_delta)

        # Draw HUD with difficulty panel
        gs.draw(app.screen)

        # Trigger Game Over and Restart -> difficulty resets to Easy
        crash_enemy = Enemy(gs.road, lane=1)
        crash_enemy.rect.center = gs.player.rect.center
        crash_enemy.y = float(crash_enemy.rect.y)
        gs.enemies.append(crash_enemy)
        gs.update(1 / 60)
        self.assertEqual(app.state_manager.current_state_name, config.STATE_GAME_OVER)

        restart_btn = app.state_manager.current_screen.buttons[0]
        click_evt = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, {"pos": restart_btn.rect.center, "button": 1}
        )
        app.state_manager.handle_event(click_evt)

        self.assertEqual(app.state_manager.current_state_name, config.STATE_RACING)
        self.assertEqual(gs.difficulty.level, "Easy")
        self.assertEqual(gs.difficulty.enemy_speed, config.ENEMY_SPEED)
        self.assertEqual(gs.difficulty.spawn_interval, config.ENEMY_SPAWN_INTERVAL)


if __name__ == "__main__":
    unittest.main()
