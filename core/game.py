"""Application lifecycle manager for Speed Rush."""

import pygame

import config
from core.game_loop import GameLoop
from core.state_manager import StateManager
from graphics_lab.graphics_screen import GraphicsLabScreen
from screens.game_over import GameOverScreen
from screens.game_screen import GameScreen
from screens.main_menu import MainMenuScreen
from systems.scoring import ScoreManager


class Game:
    """Initializes Pygame, wires screens into the StateManager, and runs the loop."""

    def __init__(self):
        pygame.init()

        # Single application window shared across all screens
        self.screen = pygame.display.set_mode(
            (config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
        )
        pygame.display.set_caption(config.WINDOW_TITLE)

        self.state_manager = StateManager()
        self.score_manager = ScoreManager()
        self.game_loop = GameLoop(self.screen, self.state_manager, fps=config.FPS)

        self._register_screens()
        self.state_manager.change_state(config.STATE_MAIN_MENU)

    def _register_screens(self):
        """Create and register all application screens."""
        main_menu = MainMenuScreen(
            state_manager=self.state_manager,
            quit_callback=self.quit,
        )
        racing_screen = GameScreen(
            state_manager=self.state_manager,
            score_manager=self.score_manager,
        )
        graphics_lab_screen = GraphicsLabScreen(state_manager=self.state_manager)
        game_over_screen = GameOverScreen(
            state_manager=self.state_manager,
            score_manager=self.score_manager,
        )

        self.state_manager.register_state(config.STATE_MAIN_MENU, main_menu)
        self.state_manager.register_state(config.STATE_RACING, racing_screen)
        self.state_manager.register_state(config.STATE_GRAPHICS_LAB, graphics_lab_screen)
        self.state_manager.register_state(config.STATE_GAME_OVER, game_over_screen)

    def run(self):
        """Start the main game loop and clean up Pygame on exit."""
        try:
            self.game_loop.run()
        finally:
            pygame.quit()

    def quit(self):
        """Request a clean application shutdown."""
        self.game_loop.stop()
