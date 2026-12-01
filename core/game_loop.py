"""Main game loop handling events, frame updates, rendering, and FPS timing."""

import pygame

import config


class GameLoop:
    """Runs the fixed-cap frame loop until stopped."""

    def __init__(self, surface, state_manager, fps=config.FPS):
        self.surface = surface
        self.state_manager = state_manager
        self.fps = fps
        self.clock = pygame.time.Clock()
        self.running = False

    def stop(self):
        """Signal the loop to exit after the current frame."""
        self.running = False

    def run(self):
        """Execute the main loop at a consistent target FPS."""
        self.running = True

        while self.running:
            # Cap frame rate and compute delta time in seconds
            dt = self.clock.tick(self.fps) / 1000.0

            # 1. Process all pending OS/input events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.stop()
                    break
                self.state_manager.handle_event(event)

            if not self.running:
                break

            # 2. Update active screen logic
            self.state_manager.update(dt)

            # 3. Render active screen and present the frame
            self.state_manager.draw(self.surface)
            pygame.display.flip()
