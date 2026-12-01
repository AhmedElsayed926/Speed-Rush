"""Shared configuration constants for Speed Rush."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Window settings
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 640
FPS = 60
WINDOW_TITLE = "Speed Rush"

# Application state identifiers
STATE_MAIN_MENU = "main_menu"
STATE_RACING = "racing"
STATE_GRAPHICS_LAB = "graphics_lab"
STATE_GAME_OVER = "game_over"

# Color palette (modern dark arcade theme)
BG_DARK = (15, 18, 30)
BG_PANEL = (24, 29, 48)
GRID_LINE = (28, 35, 58)

ACCENT_CYAN = (0, 210, 255)
ACCENT_RED = (235, 55, 75)
ACCENT_AMBER = (255, 190, 45)

TEXT_WHITE = (242, 245, 252)
TEXT_MUTED = (155, 165, 190)

BUTTON_BG = (32, 39, 64)
BUTTON_HOVER = (48, 60, 96)
BUTTON_BORDER = (70, 90, 140)
EXIT_HOVER = (155, 42, 58)

# Road design and scrolling settings
ROAD_LANES = 4
ROAD_WIDTH_RATIO = 0.48
ROAD_SHOULDER_WIDTH = 16
ROAD_SCROLL_SPEED = 300  # Pixels per second
ROAD_DASH_LENGTH = 44
ROAD_DASH_GAP = 36
ROAD_CURB_LENGTH = 40

# Road environment colors
GRASS_GREEN = (34, 112, 52)
GRASS_STRIPE = (40, 126, 60)
ROAD_ASPHALT = (44, 48, 58)
ROAD_BOUNDARY = (238, 242, 248)
LANE_MARKING = (238, 242, 248)
CURB_RED = (210, 50, 60)
CURB_WHITE = (238, 242, 248)

# Player car settings
PLAYER_WIDTH = 52
PLAYER_HEIGHT = 92
PLAYER_SPEED = 390  # Pixels per second
PLAYER_BOTTOM_MARGIN = 36
PLAYER_ROAD_PADDING = 6

PLAYER_BODY_COLOR = (220, 48, 65)
PLAYER_BODY_SHADE = (175, 32, 48)
PLAYER_STRIPE_COLOR = (245, 248, 255)
PLAYER_TRIM_COLOR = (26, 30, 40)
PLAYER_WHEEL_COLOR = (20, 22, 28)
PLAYER_WINDOW_COLOR = (115, 205, 245)
PLAYER_HEADLIGHT_COLOR = (255, 245, 175)
PLAYER_TAILLIGHT_COLOR = (255, 60, 60)

# Enemy car settings
ENEMY_WIDTH = 52
ENEMY_HEIGHT = 92
ENEMY_SPEED = 170  # Pixels per second (downward)
ENEMY_SPAWN_INTERVAL = 1.8  # Seconds between spawn attempts
ENEMY_MIN_SPAWN_GAP = 220  # Minimum vertical clearance in the same lane

# Distinct (body, shade) palettes so enemies contrast with the red player car
ENEMY_COLOR_PALETTES = (
    ((45, 145, 235), (30, 105, 180)),   # Electric blue
    ((46, 185, 115), (32, 138, 84)),    # Emerald green
    ((240, 165, 35), (190, 122, 20)),   # Amber orange
    ((155, 90, 225), (115, 60, 175)),   # Violet purple
    ((40, 195, 205), (26, 145, 155)),   # Teal cyan
)

# Scoring settings
POINTS_PER_PASS = 10
HIGH_SCORE_FILE = BASE_DIR / "data" / "high_score.json"

# Nitro boost settings
NITRO_DURATION = 3.0  # Seconds
NITRO_COOLDOWN = 5.0  # Seconds
NITRO_SPEED_MULTIPLIER = 1.65

NITRO_READY_COLOR = (46, 204, 113)
NITRO_ACTIVE_COLOR = (0, 225, 255)
NITRO_COOLDOWN_COLOR = (255, 165, 45)

# Dynamic difficulty settings
DIFFICULTY_EASY_MAX_SCORE = 50
DIFFICULTY_MEDIUM_MAX_SCORE = 100
DIFFICULTY_HARD_MAX_SCORE = 200
DIFFICULTY_MAX_PROGRESS_SCORE = 250

DIFFICULTY_MAX_ENEMY_SPEED = 320.0
DIFFICULTY_MIN_SPAWN_INTERVAL = 0.80
DIFFICULTY_MIN_SPAWN_GAP = 130.0

DIFFICULTY_COLORS = {
    "Easy": (46, 204, 113),
    "Medium": (255, 190, 45),
    "Hard": (255, 115, 55),
    "Extreme": (235, 55, 75),
}






