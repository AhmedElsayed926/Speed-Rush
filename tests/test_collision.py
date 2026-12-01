"""Tests for collision detection, Game Over transition, and Restart flow."""

import unittest

import pygame

import config
from core.game import Game
from entities.enemy import Enemy
from entities.player import Player
from entities.road import Road
from systems.collision import check_rect_collision, find_colliding_enemy, has_collision


class TestCollisionAndGameOver(unittest.TestCase):
    """Verify collision detection, Game Over state, Restart, and navigation."""

    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.road = Road(config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
        self.player = Player(self.road)

    def test_overlapping_cars_detect_collision(self):
        enemy = Enemy(self.road, lane=1)
        enemy.rect.topleft = (self.player.rect.x + 10, self.player.rect.y + 10)
        self.assertTrue(check_rect_collision(self.player.rect, enemy.rect))
        self.assertIs(find_colliding_enemy(self.player, [enemy]), enemy)
        self.assertTrue(has_collision(self.player, [enemy]))

    def test_non_overlapping_cars_no_collision(self):
        enemy = Enemy(self.road, lane=0)
        enemy.rect.bottom = self.player.rect.top - 20
        self.assertFalse(check_rect_collision(self.player.rect, enemy.rect))
        self.assertIsNone(find_colliding_enemy(self.player, [enemy]))
        self.assertFalse(has_collision(self.player, [enemy]))

    def test_collisions_across_all_road_lanes(self):
        for lane in range(self.road.lanes):
            enemy = Enemy(self.road, lane=lane)
            # Align player horizontally with this lane and vertically with enemy
            self.player.rect.centerx = enemy.rect.centerx
            enemy.rect.centery = self.player.rect.centery
            self.assertTrue(
                has_collision(self.player, [enemy]),
                f"Expected collision in lane {lane}",
            )

    def test_collision_triggers_game_over_once(self):
        app = Game()
        app.state_manager.change_state(config.STATE_RACING)
        gs = app.state_manager.current_screen

        # Spy on change_state calls
        transitions = []
        original_change_state = app.state_manager.change_state

        def tracked_change_state(name):
            transitions.append(name)
            return original_change_state(name)

        app.state_manager.change_state = tracked_change_state

        # Place an enemy overlapping the player
        enemy = Enemy(gs.road, lane=1)
        enemy.rect.center = gs.player.rect.center
        enemy.y = float(enemy.rect.y)
        gs.enemies.append(enemy)

        gs.update(1 / 60)
        self.assertTrue(gs.is_game_over)
        self.assertEqual(app.state_manager.current_state_name, config.STATE_GAME_OVER)
        self.assertEqual(transitions, [config.STATE_GAME_OVER])

        # Subsequent updates on GameScreen while is_game_over=True must do nothing
        gs.update(1 / 60)
        self.assertEqual(transitions, [config.STATE_GAME_OVER])

    def test_restart_resets_player_enemies_and_spawn_timer(self):
        app = Game()
        app.state_manager.change_state(config.STATE_RACING)
        gs = app.state_manager.current_screen

        # Mutate player position, enemies, and spawn timer, then trigger collision
        gs.player.x = float(gs.player.min_x)
        gs.player.rect.x = int(gs.player.x)
        gs.spawn_timer = 0.75
        enemy = Enemy(gs.road, lane=0)
        enemy.rect.center = gs.player.rect.center
        enemy.y = float(enemy.rect.y)
        gs.enemies.append(enemy)

        gs.update(1 / 60)
        self.assertEqual(app.state_manager.current_state_name, config.STATE_GAME_OVER)

        # Click Restart button (first button on GameOverScreen)
        game_over_screen = app.state_manager.current_screen
        game_over_screen.draw(app.screen)
        restart_btn = game_over_screen.buttons[0]
        self.assertEqual(restart_btn.text, "Restart")
        click_evt = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, {"pos": restart_btn.rect.center, "button": 1}
        )
        app.state_manager.handle_event(click_evt)

        self.assertEqual(app.state_manager.current_state_name, config.STATE_RACING)
        self.assertFalse(gs.is_game_over)
        self.assertEqual(len(gs.enemies), 0)
        self.assertEqual(gs.spawn_timer, 0.0)
        road_center = (gs.road.road_left + gs.road.road_right) // 2
        self.assertLessEqual(abs(gs.player.rect.centerx - road_center), 1)

    def test_game_over_main_menu_and_graphics_lab_navigation(self):
        app = Game()
        app.state_manager.change_state(config.STATE_GAME_OVER)
        game_over_screen = app.state_manager.current_screen

        main_menu_btn = game_over_screen.buttons[1]
        self.assertEqual(main_menu_btn.text, "Main Menu")
        click_evt = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, {"pos": main_menu_btn.rect.center, "button": 1}
        )
        app.state_manager.handle_event(click_evt)
        self.assertEqual(app.state_manager.current_state_name, config.STATE_MAIN_MENU)

        # Verify Graphics Lab navigation still works
        app.state_manager.change_state(config.STATE_GRAPHICS_LAB)
        app.state_manager.draw(app.screen)
        self.assertEqual(
            app.state_manager.current_state_name, config.STATE_GRAPHICS_LAB
        )


if __name__ == "__main__":
    unittest.main()
