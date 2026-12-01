"""Nitro boost system managing duration, cooldown, and speed multiplier."""

import config


class NitroSystem:
    """Manages the player's Nitro boost state machine: Ready -> Active -> Cooling Down."""

    STATE_READY = "ready"
    STATE_ACTIVE = "active"
    STATE_COOLDOWN = "cooldown"

    def __init__(
        self,
        duration=config.NITRO_DURATION,
        cooldown=config.NITRO_COOLDOWN,
        speed_multiplier=config.NITRO_SPEED_MULTIPLIER,
    ):
        self.duration = duration
        self.cooldown = cooldown
        self.speed_multiplier = speed_multiplier

        self.state = self.STATE_READY
        self.timer = 0.0

    @property
    def is_ready(self):
        """Return True when Nitro can be activated."""
        return self.state == self.STATE_READY

    @property
    def is_active(self):
        """Return True while Nitro boost is currently active."""
        return self.state == self.STATE_ACTIVE

    @property
    def is_cooling_down(self):
        """Return True while Nitro is recharging after use."""
        return self.state == self.STATE_COOLDOWN

    @property
    def speed_factor(self):
        """Return the active speed multiplier (1.0 when Nitro is not active)."""
        return self.speed_multiplier if self.is_active else 1.0

    @property
    def progress(self):
        """Return a normalized 0.0..1.0 fill ratio for the HUD status bar."""
        if self.is_ready:
            return 1.0
        if self.is_active:
            return max(0.0, min(1.0, self.timer / self.duration))
        return max(0.0, min(1.0, 1.0 - (self.timer / self.cooldown)))

    @property
    def status_text(self):
        """Return a human-readable status label for the HUD."""
        if self.is_ready:
            return "READY (SPACE)"
        if self.is_active:
            return f"ACTIVE ({self.timer:.1f}s)"
        return f"COOLING DOWN ({self.timer:.1f}s)"

    def activate(self):
        """Activate Nitro if ready. Return True on activation, False otherwise."""
        if not self.is_ready:
            return False

        self.state = self.STATE_ACTIVE
        self.timer = float(self.duration)
        return True

    def reset(self):
        """Reset Nitro back to the Ready state."""
        self.state = self.STATE_READY
        self.timer = 0.0

    def update(self, dt):
        """Advance Nitro active duration or cooldown timer using delta time `dt`."""
        if self.is_active:
            self.timer -= dt
            if self.timer <= 0.0:
                overflow = -self.timer
                self.state = self.STATE_COOLDOWN
                self.timer = max(0.0, self.cooldown - overflow)
                if self.timer == 0.0:
                    self.state = self.STATE_READY
        elif self.is_cooling_down:
            self.timer -= dt
            if self.timer <= 0.0:
                self.state = self.STATE_READY
                self.timer = 0.0
