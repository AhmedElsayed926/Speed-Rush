"""Dynamic difficulty progression based on the player's current score."""

import config


class DifficultyManager:
    """Computes difficulty level, enemy speed, and spawn interval from score."""

    LEVEL_EASY = "Easy"
    LEVEL_MEDIUM = "Medium"
    LEVEL_HARD = "Hard"
    LEVEL_EXTREME = "Extreme"

    def __init__(
        self,
        base_speed=config.ENEMY_SPEED,
        max_speed=config.DIFFICULTY_MAX_ENEMY_SPEED,
        base_spawn_interval=config.ENEMY_SPAWN_INTERVAL,
        min_spawn_interval=config.DIFFICULTY_MIN_SPAWN_INTERVAL,
        base_spawn_gap=config.ENEMY_MIN_SPAWN_GAP,
        min_spawn_gap=config.DIFFICULTY_MIN_SPAWN_GAP,
        max_progress_score=config.DIFFICULTY_MAX_PROGRESS_SCORE,
    ):
        self.base_speed = float(base_speed)
        self.max_speed = float(max_speed)
        self.base_spawn_interval = float(base_spawn_interval)
        self.min_spawn_interval = float(min_spawn_interval)
        self.base_spawn_gap = float(base_spawn_gap)
        self.min_spawn_gap_limit = float(min_spawn_gap)
        self.max_progress_score = float(max_progress_score)

        self.level = self.LEVEL_EASY
        self.enemy_speed = self.base_speed
        self.spawn_interval = self.base_spawn_interval
        self.min_spawn_gap = self.base_spawn_gap

    def reset(self):
        """Reset difficulty back to Easy."""
        self.update(0)

    def _determine_level(self, score):
        """Map score to one of the four difficulty tiers."""
        if score <= config.DIFFICULTY_EASY_MAX_SCORE:
            return self.LEVEL_EASY
        if score <= config.DIFFICULTY_MEDIUM_MAX_SCORE:
            return self.LEVEL_MEDIUM
        if score <= config.DIFFICULTY_HARD_MAX_SCORE:
            return self.LEVEL_HARD
        return self.LEVEL_EXTREME

    def update(self, score):
        """Update difficulty level, enemy speed, and spawn interval for `score`."""
        clamped_score = max(0, score)
        self.level = self._determine_level(clamped_score)

        # Smoothly interpolate speed and spawn interval to avoid sudden jumps
        progress = min(1.0, clamped_score / self.max_progress_score)
        self.enemy_speed = self.base_speed + (
            self.max_speed - self.base_speed
        ) * progress
        self.spawn_interval = self.base_spawn_interval - (
            self.base_spawn_interval - self.min_spawn_interval
        ) * progress
        self.min_spawn_gap = self.base_spawn_gap - (
            self.base_spawn_gap - self.min_spawn_gap_limit
        ) * progress
