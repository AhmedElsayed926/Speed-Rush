"""Scoring and high-score persistence for Speed Rush."""

import json
from pathlib import Path

import config


class ScoreManager:
    """Tracks the current race score and persists the high score to JSON."""

    def __init__(
        self,
        high_score_path=config.HIGH_SCORE_FILE,
        points_per_pass=config.POINTS_PER_PASS,
    ):
        self.high_score_path = Path(high_score_path)
        self.points_per_pass = points_per_pass
        self.score = 0
        self.high_score = self._load_high_score()

    def _load_high_score(self):
        """Load the saved high score safely, defaulting to 0 on missing or bad data."""
        try:
            with self.high_score_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return 0

        if not isinstance(data, dict):
            return 0

        raw_value = data.get("high_score", 0)
        if isinstance(raw_value, bool) or not isinstance(raw_value, int):
            return 0

        return max(0, raw_value)

    def _save_high_score(self):
        """Write the current high score to JSON."""
        try:
            self.high_score_path.parent.mkdir(parents=True, exist_ok=True)
            with self.high_score_path.open("w", encoding="utf-8") as file:
                json.dump({"high_score": self.high_score}, file, indent=2)
        except OSError:
            pass

    def reset(self):
        """Reset the current score for a new race while preserving the high score."""
        self.score = 0

    def add_points(self, points):
        """Add points to the current score and update the high score immediately."""
        self.score += points
        if self.score > self.high_score:
            self.high_score = self.score
            self._save_high_score()

    def update_from_enemies(self, player, enemies):
        """Award points once for each enemy car that completely passes the player."""
        for enemy in enemies:
            if not enemy.passed and enemy.rect.top > player.rect.bottom:
                enemy.passed = True
                self.add_points(self.points_per_pass)
