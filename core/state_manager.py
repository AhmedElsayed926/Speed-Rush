"""Manages application screen states and transitions."""


class StateManager:
    """Keeps track of registered screens and delegates loop calls to the active one."""

    def __init__(self):
        self.states = {}
        self.current_state_name = None
        self.current_screen = None

    def register_state(self, name, screen):
        """Register a screen instance under a unique state name."""
        self.states[name] = screen

    def change_state(self, name):
        """Switch the active screen to the one registered under `name`."""
        if name not in self.states:
            raise ValueError(f"Unknown state: {name!r}")

        if self.current_screen is not None and hasattr(self.current_screen, "on_exit"):
            self.current_screen.on_exit()

        self.current_state_name = name
        self.current_screen = self.states[name]

        if hasattr(self.current_screen, "on_enter"):
            self.current_screen.on_enter()

    def handle_event(self, event):
        """Forward a Pygame event to the active screen."""
        if self.current_screen is not None:
            self.current_screen.handle_event(event)

    def update(self, dt):
        """Update the active screen with elapsed frame time `dt` (in seconds)."""
        if self.current_screen is not None:
            self.current_screen.update(dt)

    def draw(self, surface):
        """Render the active screen onto the main display surface."""
        if self.current_screen is not None:
            self.current_screen.draw(surface)
