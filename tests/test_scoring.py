"""Tests for scoring, high-score persistence, HUD, and Restart behavior."""

import json
from pathlib import Path
import tempfile
import unittest

import pygame

import config
from core.game import Game
from entities.enemy import Enemy
from entities.player import Player
from entities.road import Road
from systems.scoring import ScoreManager


class TestScoringSystem(unittest.TestCase):
    """Verify passing-enemy scoring, high-score persistence, HUD, and Restart."""

    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.high_score_file = Path(self.temp_dir.name) / "high_score.json"
        self.road = Road(config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
        self.player = Player(self.road)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_passing_enemy_awards_points_once(self):
        manager = ScoreManager(high_score_path=self.high_score_file)
        enemy = Enemy(self.road, lane=0)

        # Enemy is still above or beside player -> no points yet
        enemy.rect.top = self.player.rect.bottom
        manager.update_from_enemies(self.player, [enemy])
        self.assertEqual(manager.score, 0)
        self.assertFalse(enemy.passed)

        # Enemy completely passes the player -> awards POINTS_PER_PASS once
        enemy.rect.top = self.player.rect.bottom + 1
        manager.update_from_enemies(self.player, [enemy])
        self.assertEqual(manager.score, config.POINTS_PER_PASS)
        self.assertTrue(enemy.passed)

        # Repeated updates with the same enemy must not award points again
        enemy.rect.top += 20
        manager.update_from_enemies(self.player, [enemy])
        manager.update_from_enemies(self.player, [enemy])
        self.assertEqual(manager.score, config.POINTS_PER_PASS)

    def test_high_score_updates_immediately_and_persists(self):
        manager1 = ScoreManager(high_score_path=self.high_score_file)
        self.assertEqual(manager1.high_score, 0)

        manager1.add_points(20)
        self.assertEqual(manager1.score, 20)
        self.assertEqual(manager1.high_score, 20)

        # Fresh ScoreManager simulates restarting the application
        manager2 = ScoreManager(high_score_path=self.high_score_file)
        self.assertEqual(manager2.score, 0)
        self.assertEqual(manager2.high_score, 20)

    def test_invalid_or_missing_high_score_json_handled_safely(self):
        # Missing file
        missing_path = Path(self.temp_dir.name) / "missing.json"
        self.assertEqual(ScoreManager(high_score_path=missing_path).high_score, 0)

        # Corrupted JSON
        self.high_score_file.write_text("{not valid json", encoding="utf-8")
        self.assertEqual(
            ScoreManager(high_score_path=self.high_score_file).high_score, 0
        )

        # Wrong types / negative / bool values
        for bad_payload in (
            [1, 2, 3],
            {"high_score": "100"},
            {"high_score": True},
            {"high_score": -50},
        ):
            self.high_score_file.write_text(
                json.dumps(bad_payload), encoding="utf-8"
            )
            self.assertEqual(
                ScoreManager(high_score_path=self.high_score_file).high_score, 0
            )

    def test_restart_resets_score_but_preserves_high_score(self):
        app = Game()
        app.score_manager.high_score_path = self.high_score_file
        app.score_manager.high_score = 0

        app.state_manager.change_state(config.STATE_RACING)
        gs = app.state_manager.current_screen

        # Spawn an enemy in lane 0 (away from center player) that has passed player
        enemy = Enemy(gs.road, lane=0)
        enemy.rect.top = gs.player.rect.bottom + 5
        enemy.y = float(enemy.rect.y)
        gs.enemies.append(enemy)

        gs.update(1 / 60)
        self.assertEqual(app.score_manager.score, config.POINTS_PER_PASS)
        self.assertEqual(app.score_manager.high_score, config.POINTS_PER_PASS)
        gs.draw(app.screen)

        # Trigger collision -> Game Over
        crash_enemy = Enemy(gs.road, lane=1)
        crash_enemy.rect.center = gs.player.rect.center
        crash_enemy.y = float(crash_enemy.rect.y)
        gs.enemies.append(crash_enemy)
        gs.update(1 / 60)
        self.assertEqual(app.state_manager.current_state_name, config.STATE_GAME_OVER)

        game_over_screen = app.state_manager.current_screen
        game_over_screen.draw(app.screen)

        # Click Restart
        restart_btn = game_over_screen.buttons[0]
        click_evt = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, {"pos": restart_btn.rect.center, "button": 1}
        )
        app.state_manager.handle_event(click_evt)

        self.assertEqual(app.state_manager.current_state_name, config.STATE_RACING)
        self.assertEqual(app.score_manager.score, 0)
        self.assertEqual(app.score_manager.high_score, config.POINTS_PER_PASS)

        # Verify Main Menu and Graphics Lab navigation still work
        app.state_manager.change_state(config.STATE_MAIN_MENU)
        app.state_manager.draw(app.screen)
        app.state_manager.change_state(config.STATE_GRAPHICS_LAB)
        app.state_manager.draw(app.screen)
        self.assertEqual(
            app.state_manager.current_state_name, config.STATE_GRAPHICS_LAB
        )


if __name__ == "__main__":
    unittest.main()
