import os
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame
import random
import sys
import math
import ctypes

# =========================================================
# INITIALIZATION & WINDOW
# =========================================================
def resource_path(relative_path):
    base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base_path, relative_path)

pygame.init()

icon = pygame.image.load("logo.ico")
pygame.display.set_icon(icon)

WIDTH = 1280
HEIGHT = 720
MIN_WIDTH = 900
MIN_HEIGHT = 560
WORLD_WIDTH = 3200
WORLD_HEIGHT = 1800

def resource_path(filename):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, filename)

def icon_path(filename):
    local_path = resource_path(filename)
    if os.path.exists(local_path):
        return local_path
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), filename)

if sys.platform == "win32":
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("TagGame.App")
    except (AttributeError, OSError):
        pass

window_icon = None
for icon_file in ("logo.ico"):
    try:
        window_icon = pygame.image.load(icon_path(icon_file))
        break
    except (FileNotFoundError, pygame.error):
        pass

screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Tag Game")
if window_icon:
    pygame.display.set_icon(window_icon.convert_alpha())

clock = pygame.time.Clock()
FPS = 60
gradient_cache = {}

def resize_window(width, height):
    global WIDTH, HEIGHT, screen, gradient_cache
    WIDTH = max(MIN_WIDTH, width)
    HEIGHT = max(MIN_HEIGHT, height)
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Tag Game")
    if window_icon:
        pygame.display.set_icon(window_icon.convert_alpha())
    gradient_cache = {}

# =========================================================
# COLOURS & THEMES
# =========================================================
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
BLUE = (60, 140, 255)
PINK = (255, 80, 190)
GREEN = (80, 255, 140)
ORANGE = (255, 170, 70)
PURPLE = (170, 90, 255)
YELLOW = (255, 240, 90)
RED = (255, 90, 90)
CYAN = (90, 255, 255)

COLOUR_OPTIONS = [
    ("Blue", BLUE), ("Pink", PINK), ("Green", GREEN), ("Orange", ORANGE),
    ("Purple", PURPLE), ("Yellow", YELLOW), ("Red", RED), ("Cyan", CYAN),
]

# =========================================================
# SETTINGS & GLOBALS
# =========================================================
settings = {
    "game_time": 60,
    "double_jump": True,
    "map_index": 0,
    "blue_colour": BLUE,
    "pink_colour": PINK,
    "blue_name": "Player 1",
    "pink_name": "Player 2",
    "global_volume": 80,
    "sfx_volume": 80,
    "music_volume": 80,
    "powerups_enabled": True,
    "enabled_powerups": {
        "speed": True,
        "jump_boost": True,
        "invisibility": True,
        "shield": True,
        "teleport": True,
        "freeze_tag": True,
        "clone_decoy": True,
        "magnet_repulse": True,
        "swap_places": True,
        "ground_slam": True,
    },
    "powerup_spawn_speed": 1.0,
    "bot_mode": 0,
    "bot_difficulty": "Normal",
    "portal_count": 2
}

# PHYSICS CONSTANTS
GRAVITY = 0.75
ACCEL = 0.7
FRICTION = 0.14
MAX_SPEED = 9.5
JUMP_POWER = -16.5
PLAYER_SIZE = 52
TAG_COOLDOWN = 50

# CAMERA GLOBALS
camera_x = 0
camera_y = 0
camera_zoom = 1.0

# FONTS
TITLE_FONT = pygame.font.SysFont("arialblack", 80)
MENU_TITLE_FONT = pygame.font.SysFont("arialblack", 92)
BIG_FONT   = pygame.font.SysFont("arialblack", 38)
FONT       = pygame.font.SysFont("arial", 28)
SMALL_FONT = pygame.font.SysFont("arial", 19)
TINY_FONT  = pygame.font.SysFont("arialblack", 15)

# =========================================================
# POWERUP CONSTANTS
# =========================================================
POWERUP_SIZE = 40                   # pixel diameter of collectible

POWERUP_DURATION = {
    "speed":        600,            # 10 s  @ 60 fps
    "jump_boost":   600,            # 10 s
    "invisibility": 420,            # 7  s
    "shield":       5 * FPS,         # 5 s
    "teleport":       0,            # instant — no duration
    "freeze_tag":     0,            # one-time use
    "clone_decoy":  15 * FPS,       # 15 s
    "magnet_repulse": 0,            # one-time use
    "swap_places":    0,            # instant on pickup
    "ground_slam":  15 * FPS,       # 15 s
}

POWERUP_COLOURS = {
    "speed":        (255, 220, 30),
    "jump_boost":   (40,  200, 255),
    "invisibility": (200,  60, 255),
    "shield":       (50,  255, 160),
    "teleport":     (255, 110,  50),
    "freeze_tag":   (120, 225, 255),
    "clone_decoy":  (145, 220, 255),
    "magnet_repulse": (255, 110, 80),
    "swap_places":  (255, 210, 80),
    "ground_slam":  (90,  170, 255),
}

POWERUP_LABELS = {
    "speed":        "SPEED",
    "jump_boost":   "JUMP",
    "invisibility": "INVISIBLE",
    "shield":       "SHIELD",
    "teleport":     "TELEPORT",
    "freeze_tag":   "FREEZE",
    "clone_decoy":  "CLONE",
    "magnet_repulse": "MAGNET",
    "swap_places":  "SWAP",
    "ground_slam":  "SLAM",
}

POWERUP_SHORT_LABELS = {
    "speed":        "SPEED",
    "jump_boost":   "JUMP",
    "invisibility": "INVIS",
    "shield":       "SHIELD",
    "teleport":     "TELE",
    "freeze_tag":   "FREEZE",
    "clone_decoy":  "CLN",
    "magnet_repulse": "MAGNET",
    "swap_places":  "SWP",
    "ground_slam":  "SLM",
}

POWERUP_TYPES      = list(POWERUP_DURATION.keys())
POWERUP_SPAWN_SECS = 6              # new powerup every N seconds
POWERUP_SPAWN_SPEEDS = [0.5, 1.0, 2.0]
MAX_ACTIVE_POWERUPS = 4
JUMP_BOOST_MULTIPLIER = 1.55
POWERUP_SPAWN_BAG = []
BOT_MODES = ["Humans", "P1 Bot", "P2 Bot", "Bots"]
BOT_DIFFICULTIES = ["Easy", "Normal", "Challenge", "Hard", "Impossible"]
BOT_SETTINGS = {
    "Easy":       {"speed": 1.0, "jump_range": 60,  "reaction": 40, "mistake": 0.22},
    "Normal":     {"speed": 1.0, "jump_range": 110, "reaction": 22, "mistake": 0.10},
    "Challenge":  {"speed": 1.0, "jump_range": 160, "reaction": 10, "mistake": 0.04},
    "Hard":       {"speed": 1.0, "jump_range": 220, "reaction": 4,  "mistake": 0.01},
    "Impossible": {"speed": 1.0, "jump_range": 300, "reaction": 1,  "mistake": 0.0},
}
PORTAL_COUNT_OPTIONS = [0, 2, 4, 6, 8]
PORTAL_PAIR_COLOURS = [
    (60, 140, 255),
    (80, 255, 140),
    (170, 90, 255),
    (255, 90, 90),
]



# =========================================================
# MAP DEFINITIONS
# =========================================================
MAPS = [
    {
        "name": "Sky Ruins",
        "background_top": (120, 200, 255),
        "background_bottom": (60, 80, 160),
        "platforms": [
            (0, 1700, 3200, 100), (200, 1450, 300, 30), (600, 1300, 250, 30),
            (1000, 1150, 250, 30), (1400, 1000, 250, 30), (1800, 1150, 250, 30),
            (2200, 1300, 250, 30), (2600, 1450, 300, 30), (1200, 800, 400, 30),
            (2000, 750, 400, 30)
        ]
    },
    {
        "name": "Lava Core",
        "background_top": (255, 120, 60),
        "background_bottom": (80, 0, 0),
        "platforms": [
            (0, 1700, 3200, 100), (300, 1500, 400, 30), (900, 1350, 300, 30),
            (1400, 1200, 300, 30), (2000, 1050, 300, 30), (2500, 1200, 400, 30),
            (1200, 850, 600, 30), (1700, 650, 400, 30)
        ]
    },
    {
        "name": "Forest Canopy",
        "background_top": (130, 230, 160),
        "background_bottom": (25, 90, 65),
        "platforms": [
            (0, 1700, 3200, 100), (180, 1510, 420, 30), (760, 1380, 280, 30),
            (1160, 1240, 360, 30), (1660, 1100, 280, 30), (2100, 1250, 360, 30),
            (2600, 1450, 420, 30), (520, 1060, 340, 30), (1320, 850, 560, 30),
            (2300, 920, 340, 30), (940, 610, 300, 30), (1960, 620, 300, 30)
        ]
    },
    {
        "name": "Crystal Cavern",
        "background_top": (70, 210, 230),
        "background_bottom": (30, 30, 95),
        "platforms": [
            (0, 1700, 3200, 100), (220, 1500, 300, 30), (620, 1320, 300, 30),
            (1040, 1500, 260, 30), (1430, 1290, 340, 30), (1900, 1480, 260, 30),
            (2340, 1310, 300, 30), (2780, 1500, 280, 30), (460, 940, 420, 30),
            (1120, 760, 300, 30), (1600, 920, 360, 30), (2180, 740, 300, 30),
            (2580, 960, 380, 30)
        ]
    },
    {
        "name": "Neon Rooftops",
        "background_top": (40, 35, 80),
        "background_bottom": (10, 10, 25),
        "platforms": [
            (0, 1700, 3200, 100), (160, 1480, 520, 30), (840, 1390, 360, 30),
            (1360, 1520, 420, 30), (1960, 1360, 360, 30), (2500, 1480, 520, 30),
            (360, 1040, 320, 30), (820, 880, 380, 30), (1380, 1030, 420, 30),
            (2000, 860, 380, 30), (2520, 1030, 320, 30), (1300, 610, 600, 30)
        ]
    },
    {
        "name": "Moon Base",
        "background_top": (95, 105, 150),
        "background_bottom": (18, 24, 48),
        "platforms": [
            (0, 1700, 3200, 100), (260, 1530, 380, 30), (760, 1410, 260, 30),
            (1180, 1280, 260, 30), (1560, 1160, 260, 30), (1940, 1280, 260, 30),
            (2360, 1410, 260, 30), (2660, 1530, 380, 30), (520, 960, 420, 30),
            (1140, 800, 320, 30), (1740, 800, 320, 30), (2260, 960, 420, 30),
            (1400, 560, 400, 30)
        ]
    },
    {
        "name": "Pirate Docks",
        "background_top": (115, 190, 230),
        "background_bottom": (20, 75, 110),
        "platforms": [
            (0, 1700, 3200, 100), (180, 1510, 460, 30), (760, 1510, 460, 30),
            (1360, 1510, 460, 30), (1960, 1510, 460, 30), (2560, 1510, 460, 30),
            (420, 1220, 300, 30), (920, 1080, 320, 30), (1420, 1240, 360, 30),
            (1960, 1080, 320, 30), (2480, 1220, 300, 30), (720, 760, 420, 30),
            (1480, 660, 360, 30), (2140, 760, 420, 30)
        ]
    },
    {
        "name": "Clockwork Tower",
        "background_top": (235, 205, 130),
        "background_bottom": (75, 70, 90),
        "platforms": [
            (0, 1700, 3200, 100), (260, 1500, 350, 30), (880, 1370, 300, 30),
            (1480, 1500, 260, 30), (2020, 1370, 300, 30), (2590, 1500, 350, 30),
            (500, 1120, 260, 30), (920, 980, 320, 30), (1440, 850, 320, 30),
            (1960, 980, 320, 30), (2440, 1120, 260, 30), (1180, 580, 260, 30),
            (1760, 580, 260, 30), (1420, 380, 360, 30)
        ]
    },
    {
        "name": "Sky Expanse (Huge)",
        "world_width": 5600,
        "world_height": 2300,
        "background_top": (125, 210, 255),
        "background_bottom": (45, 70, 150),
        "platforms": [
            (0, 2200, 5600, 100), (220, 1980, 420, 30), (820, 1840, 360, 30),
            (1380, 1700, 420, 30), (1980, 1560, 360, 30), (2580, 1420, 520, 30),
            (3360, 1570, 420, 30), (3960, 1750, 360, 30), (4560, 1900, 420, 30),
            (5020, 2030, 360, 30), (560, 1450, 340, 30), (1120, 1230, 420, 30),
            (1760, 1020, 520, 30), (2480, 840, 420, 30), (3220, 1010, 520, 30),
            (3980, 1210, 420, 30), (4660, 1430, 360, 30), (2260, 560, 720, 30)
        ]
    },
    {
        "name": "Deep Metro (Huge)",
        "world_width": 6000,
        "world_height": 2200,
        "background_top": (45, 55, 82),
        "background_bottom": (8, 12, 28),
        "platforms": [
            (0, 2100, 6000, 100), (180, 1880, 520, 30), (900, 1740, 420, 30),
            (1560, 1880, 560, 30), (2360, 1700, 460, 30), (3120, 1520, 620, 30),
            (4040, 1700, 460, 30), (4780, 1880, 560, 30), (5420, 1740, 380, 30),
            (520, 1360, 380, 30), (1180, 1160, 520, 30), (1960, 980, 420, 30),
            (2700, 800, 620, 30), (3600, 980, 420, 30), (4380, 1160, 520, 30),
            (5100, 1360, 380, 30), (2480, 500, 1040, 30)
        ]
    },
    {
        "name": "Giant Garden (Huge)",
        "world_width": 5400,
        "world_height": 2400,
        "background_top": (150, 235, 170),
        "background_bottom": (25, 95, 70),
        "platforms": [
            (0, 2300, 5400, 100), (260, 2050, 460, 30), (900, 1900, 380, 30),
            (1480, 1740, 440, 30), (2140, 1580, 500, 30), (2880, 1740, 440, 30),
            (3540, 1900, 380, 30), (4160, 2050, 460, 30), (4800, 1880, 380, 30),
            (520, 1540, 420, 30), (1220, 1320, 360, 30), (1800, 1100, 520, 30),
            (2580, 900, 420, 30), (3260, 1100, 520, 30), (4060, 1320, 360, 30),
            (4620, 1540, 420, 30), (2240, 620, 920, 30), (820, 820, 420, 30),
            (4140, 820, 420, 30)
        ]
    }
]

# =========================================================
# HELPER FUNCTIONS
# =========================================================
def is_huge_map(cmap):
    return "(Huge)" in cmap["name"] or "world_width" in cmap or "world_height" in cmap


def draw_gradient(surface, top, bottom):
    width, height = surface.get_size()
    key = (surface.get_size(), top, bottom)
    cached = gradient_cache.get(key)
    if cached:
        surface.blit(cached, (0, 0))
        return

    cached = pygame.Surface(surface.get_size()).convert()
    for y in range(height):
        ratio = y / height
        r = int(top[0] * (1 - ratio) + bottom[0] * ratio)
        g = int(top[1] * (1 - ratio) + bottom[1] * ratio)
        b = int(top[2] * (1 - ratio) + bottom[2] * ratio)
        pygame.draw.line(cached, (r, g, b), (0, y), (width, y))
    gradient_cache[key] = cached
    surface.blit(cached, (0, 0))

def draw_world_backdrop(surface, cmap):
    tick = pygame.time.get_ticks() / 1000
    horizon = int(HEIGHT * 0.68)
    name = cmap["name"]

    def drifting_x(seed, speed, span=220):
        return int((seed - camera_x * speed) % (WIDTH + span) - span / 2)

    def draw_mountains(colours):
        for layer, colour, height, speed in colours:
            points = [(-40, HEIGHT)]
            for i in range(-1, 10):
                x = i * 190 - (camera_x * speed) % 190
                y = horizon + math.sin(i * 1.7 + layer) * 22 - height
                points.append((int(x), int(y)))
            points.extend([(WIDTH + 40, HEIGHT), (-40, HEIGHT)])
            pygame.draw.polygon(surface, colour, points)

    if name == "Sky Ruins":
        sun_x = int(WIDTH * 0.78 - (camera_x * 0.015) % 80)
        sun_y = int(105 + math.sin(tick * 0.35) * 8)
        pygame.draw.circle(surface, (255, 245, 170), (sun_x, sun_y), 52)
        pygame.draw.circle(surface, (255, 210, 120), (sun_x, sun_y), 52, 4)
        for i in range(7):
            x = drifting_x(i * 245 + 60, 0.045)
            y = 90 + (i * 43) % 210
            pygame.draw.ellipse(surface, (235, 250, 255), (x, y, 150, 34))
            pygame.draw.ellipse(surface, (215, 235, 245), (x + 38, y + 16, 115, 25))
        for i in range(6):
            x = drifting_x(i * 330 + 70, 0.12)
            y = 250 + (i % 3) * 55
            pygame.draw.rect(surface, (185, 178, 210), (x, y, 46, 95), border_radius=6)
            pygame.draw.rect(surface, (235, 230, 255), (x + 5, y, 36, 10), border_radius=4)
        draw_mountains([(0, (55, 95, 150), 120, 0.10), (1, (70, 125, 155), 75, 0.18)])

    elif name == "Lava Core":
        for i in range(10):
            x = drifting_x(i * 150 + 20, 0.18, 170)
            pygame.draw.polygon(surface, (40, 10, 18), [(x, HEIGHT), (x + 85, 280 + (i % 3) * 55), (x + 170, HEIGHT)])
            pygame.draw.polygon(surface, (255, 95, 25), [(x + 72, HEIGHT), (x + 88, 330 + (i % 3) * 55), (x + 106, HEIGHT)])
        for i in range(26):
            x = drifting_x(i * 83, 0.05, 100)
            y = int((i * 61 - tick * 22) % 360 + 40)
            pygame.draw.circle(surface, (255, 165, 70), (x, y), 2 + i % 3)
        pygame.draw.rect(surface, (255, 90, 30), (0, HEIGHT - 42, WIDTH, 42))
        pygame.draw.rect(surface, (255, 190, 55), (0, HEIGHT - 26, WIDTH, 10))

    elif name == "Forest Canopy":
        for i in range(13):
            x = drifting_x(i * 118, 0.20, 140)
            trunk_h = 210 + (i % 4) * 45
            pygame.draw.rect(surface, (55, 70, 42), (x + 34, HEIGHT - trunk_h, 28, trunk_h))
            pygame.draw.circle(surface, (35, 120, 65), (x + 46, HEIGHT - trunk_h), 76)
            pygame.draw.circle(surface, (70, 170, 85), (x + 5, HEIGHT - trunk_h + 25), 56)
            pygame.draw.circle(surface, (25, 95, 58), (x + 92, HEIGHT - trunk_h + 30), 62)
        for i in range(8):
            x = drifting_x(i * 210 + 40, 0.08)
            pygame.draw.line(surface, (35, 100, 55), (x, 80), (x + 80, 240), 5)

    elif name == "Crystal Cavern":
        for i in range(18):
            x = drifting_x(i * 86, 0.12, 110)
            top = 50 + (i % 5) * 34
            length = 90 + (i % 4) * 35
            colour = (80 + (i % 3) * 28, 230, 255)
            pygame.draw.polygon(surface, colour, [(x, top), (x + 24, top), (x + 12, top + length)])
            pygame.draw.polygon(surface, (215, 255, 255), [(x + 7, top + 7), (x + 15, top + 7), (x + 11, top + length - 18)])
        draw_mountains([(0, (25, 55, 105), 145, 0.09), (1, (30, 95, 130), 95, 0.16), (2, (55, 150, 165), 55, 0.24)])

    elif name == "Neon Rooftops":
        for i in range(12):
            x = drifting_x(i * 120, 0.13, 130)
            h = 150 + (i % 5) * 45
            colour = (18, 18, 42) if i % 2 else (28, 22, 56)
            pygame.draw.rect(surface, colour, (x, HEIGHT - h, 92, h))
            for row in range(4, h - 20, 34):
                glow = (255, 70, 190) if (row + i) % 2 else (80, 240, 255)
                pygame.draw.rect(surface, glow, (x + 14, HEIGHT - h + row, 14, 10))
                pygame.draw.rect(surface, glow, (x + 54, HEIGHT - h + row, 14, 10))
        pygame.draw.line(surface, (255, 70, 190), (0, 170), (WIDTH, 105), 3)
        pygame.draw.line(surface, (80, 240, 255), (0, 225), (WIDTH, 185), 2)

    elif name == "Moon Base":
        moon_x = int(WIDTH * 0.78 - (camera_x * 0.02) % 120)
        pygame.draw.circle(surface, (225, 230, 245), (moon_x, 108), 62)
        pygame.draw.circle(surface, (175, 180, 205), (moon_x - 22, 92), 12)
        pygame.draw.circle(surface, (175, 180, 205), (moon_x + 18, 124), 18)
        for i in range(32):
            x = drifting_x(i * 91, 0.04, 100)
            y = 35 + (i * 53) % 330
            pygame.draw.circle(surface, (245, 250, 255), (x, y), 1 + (i % 2))
        for i in range(7):
            x = drifting_x(i * 230 + 30, 0.11)
            pygame.draw.rect(surface, (85, 95, 120), (x, 470, 130, 70), border_radius=8)
            pygame.draw.rect(surface, (150, 170, 195), (x + 18, 445, 40, 28), border_radius=4)
        draw_mountains([(0, (60, 65, 90), 105, 0.08), (1, (75, 80, 105), 58, 0.16)])

    elif name == "Pirate Docks":
        pygame.draw.rect(surface, (25, 80, 125), (0, HEIGHT - 120, WIDTH, 120))
        for i in range(0, WIDTH, 70):
            y = HEIGHT - 95 + int(math.sin(tick * 2 + i * 0.04) * 7)
            pygame.draw.arc(surface, (90, 180, 220), (i, y, 80, 26), 0, math.pi, 3)
        for i in range(5):
            x = drifting_x(i * 310 + 20, 0.16)
            pygame.draw.polygon(surface, (95, 55, 35), [(x, 440), (x + 130, 440), (x + 105, 478), (x + 25, 478)])
            pygame.draw.line(surface, (60, 35, 25), (x + 65, 438), (x + 65, 310), 5)
            pygame.draw.polygon(surface, (235, 225, 190), [(x + 70, 315), (x + 70, 410), (x + 135, 385)])
        for i in range(7):
            x = drifting_x(i * 205, 0.10)
            pygame.draw.rect(surface, (85, 50, 28), (x, HEIGHT - 170, 24, 170))

    elif name == "Clockwork Tower":
        for i in range(9):
            x = drifting_x(i * 170 + 15, 0.10, 180)
            pygame.draw.rect(surface, (95, 80, 70), (x, 220, 95, HEIGHT - 220))
            pygame.draw.rect(surface, (195, 165, 95), (x + 10, 235, 75, 16))
            pygame.draw.circle(surface, (210, 175, 95), (x + 48, 320), 34)
            pygame.draw.line(surface, (75, 55, 45), (x + 48, 320), (x + 48, 295), 4)
            pygame.draw.line(surface, (75, 55, 45), (x + 48, 320), (x + 72, 320), 4)
        for i in range(7):
            cx = drifting_x(i * 210 + 50, 0.07)
            cy = 105 + (i % 3) * 58
            r = 22 + (i % 3) * 8
            pygame.draw.circle(surface, (225, 190, 105), (cx, cy), r, 4)
            for spoke in range(8):
                a = tick * (0.6 + i * 0.05) + spoke * math.pi / 4
                pygame.draw.line(surface, (225, 190, 105), (cx, cy),
                                 (int(cx + math.cos(a) * r), int(cy + math.sin(a) * r)), 2)

    elif name == "Sky Expanse (Huge)":
        sun_x = int(WIDTH * 0.70 - (camera_x * 0.01) % 120)
        sun_y = int(85 + math.sin(tick * 0.25) * 10)
        pygame.draw.circle(surface, (255, 248, 190), (sun_x, sun_y), 70)
        for i in range(12):
            x = drifting_x(i * 210 + 35, 0.035, 260)
            y = 70 + (i * 47) % 230
            pygame.draw.ellipse(surface, (240, 250, 255), (x, y, 210, 42))
            pygame.draw.ellipse(surface, (210, 232, 245), (x + 70, y + 22, 155, 30))
        for i in range(10):
            x = drifting_x(i * 420 + 80, 0.09, 260)
            y = 260 + (i % 4) * 72
            pygame.draw.rect(surface, (170, 170, 210), (x, y, 70, 130), border_radius=8)
            pygame.draw.rect(surface, (235, 235, 255), (x + 8, y, 54, 13), border_radius=5)
        draw_mountains([(0, (48, 84, 142), 160, 0.07), (1, (70, 120, 164), 105, 0.13), (2, (100, 155, 185), 55, 0.20)])

    elif name == "Deep Metro (Huge)":
        for i in range(16):
            x = drifting_x(i * 155, 0.11, 170)
            h = 180 + (i % 6) * 38
            pygame.draw.rect(surface, (18, 22, 38), (x, HEIGHT - h, 118, h), border_radius=3)
            pygame.draw.rect(surface, (65, 75, 105), (x + 8, HEIGHT - h + 14, 102, 12))
            for row in range(42, h - 24, 44):
                light = (255, 210, 95) if (row + i) % 3 else (90, 225, 255)
                pygame.draw.rect(surface, light, (x + 18, HEIGHT - h + row, 20, 9))
                pygame.draw.rect(surface, light, (x + 72, HEIGHT - h + row, 20, 9))
        for i in range(0, WIDTH, 120):
            pygame.draw.line(surface, (80, 95, 140), (i, 120), (i + 80, HEIGHT - 120), 2)
        pygame.draw.rect(surface, (12, 16, 28), (0, HEIGHT - 58, WIDTH, 58))
        pygame.draw.line(surface, (255, 210, 90), (0, HEIGHT - 42), (WIDTH, HEIGHT - 42), 3)

    elif name == "Giant Garden (Huge)":
        for i in range(18):
            x = drifting_x(i * 145 + 20, 0.16, 180)
            trunk_h = 260 + (i % 5) * 58
            pygame.draw.rect(surface, (58, 76, 44), (x + 42, HEIGHT - trunk_h, 34, trunk_h))
            pygame.draw.circle(surface, (30, 120, 70), (x + 58, HEIGHT - trunk_h), 98)
            pygame.draw.circle(surface, (70, 175, 90), (x + 5, HEIGHT - trunk_h + 36), 72)
            pygame.draw.circle(surface, (40, 105, 75), (x + 120, HEIGHT - trunk_h + 38), 78)
        for i in range(11):
            x = drifting_x(i * 250 + 45, 0.07, 260)
            pygame.draw.line(surface, (45, 120, 65), (x, 55), (x + 100, 270), 6)
            pygame.draw.circle(surface, (235, 130, 210), (x + 100, 270), 18)
        draw_mountains([(0, (40, 95, 68), 110, 0.08), (1, (70, 135, 82), 65, 0.15)])

    else:
        draw_mountains([(0, (35, 60, 100), 135, 0.10), (1, (45, 95, 115), 95, 0.16)])

def draw_text(surface, text, font, colour, x, y, center=False):
    img = font.render(text, True, colour)
    rect = img.get_rect(topleft=(x, y))
    if center: rect.centerx = x
    surface.blit(img, rect)

def draw_text_fit(surface, text, font, colour, rect, center=True):
    img = font.render(text, True, colour)
    max_w = max(20, rect.width - 80)
    max_h = max(12, rect.height - 10)
    scale = min(max_w / img.get_width(), max_h / img.get_height(), 1.0)
    if scale < 1.0:
        size = (max(1, int(img.get_width() * scale)), max(1, int(img.get_height() * scale)))
        img = pygame.transform.smoothscale(img, size)

    img_rect = img.get_rect()
    if center:
        img_rect.center = rect.center
    else:
        img_rect.midleft = (rect.left + 48, rect.centery)
    surface.blit(img, img_rect)

def draw_panel(surface, rect, fill=(12, 18, 34, 185), border=(255, 255, 255, 80)):
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(panel, fill, panel.get_rect(), border_radius=18)
    pygame.draw.rect(panel, border, panel.get_rect(), width=2, border_radius=18)
    surface.blit(panel, rect.topleft)

def draw_volume_bar(surface, x, y, value, selected):
    bar_width = 330
    bar_height = 18
    fill_width = int(bar_width * (value / 100))
    outline = YELLOW if selected else WHITE
    pygame.draw.rect(surface, (35, 35, 45), (x, y, bar_width, bar_height), border_radius=9)
    pygame.draw.rect(surface, GREEN, (x, y, fill_width, bar_height), border_radius=9)
    pygame.draw.rect(surface, outline, (x, y, bar_width, bar_height), width=3, border_radius=9)

def apply_volume_settings():
    global_multiplier = settings["global_volume"] / 100
    music_volume = global_multiplier * (settings["music_volume"] / 100)
    if pygame.mixer.get_init():
        pygame.mixer.music.set_volume(music_volume)

def effective_sfx_volume():
    return (settings["global_volume"] / 100) * (settings["sfx_volume"] / 100)

def world_to_screen(x, y):
    sx = (x - camera_x) * camera_zoom
    sy = (y - camera_y) * camera_zoom
    return sx, sy

def bush_on_platform(platform):
    margin = 45
    left = platform.rect.left + margin
    right = platform.rect.right - margin
    x = random.randint(left, right) if left <= right else platform.rect.centerx
    y = platform.rect.top - 30
    return Bush(x, y)

def portal_on_platform(platform, fraction, colour):
    portal_w, portal_h = 70, 100
    x = platform.rect.left + int((platform.rect.width - portal_w) * fraction)
    x = max(platform.rect.left, min(x, platform.rect.right - portal_w))
    y = platform.rect.top - portal_h
    return Portal(x, y, colour)


def make_portal_pairs(platforms):
    count = settings["portal_count"]
    if count <= 0:
        return []

    usable = platforms[1:] if len(platforms) > 1 else platforms
    pairs = []
    placed = []
    fractions = [0.18, 0.82, 0.35, 0.65, 0.50, 0.25, 0.75, 0.42]
    min_gap = 28

    def place_gate(platform, start_index, colour):
        for offset in range(len(usable)):
            candidate_platform = usable[(start_index + offset) % len(usable)]
            for fraction in fractions:
                gate = portal_on_platform(candidate_platform, fraction, colour)
                if all(not gate.rect.inflate(min_gap, min_gap).colliderect(other.rect) for other in placed):
                    placed.append(gate)
                    return gate
        gate = portal_on_platform(platform, 0.5, colour)
        placed.append(gate)
        return gate

    for i in range(count // 2):
        colour = PORTAL_PAIR_COLOURS[i % len(PORTAL_PAIR_COLOURS)]
        gate_a = place_gate(usable[(i * 2) % len(usable)], i * 2, colour)
        gate_b = place_gate(usable[-(i * 2 + 1)], len(usable) - 1 - i * 2, colour)
        pairs.append((gate_a, gate_b))
    return pairs


class BotKeys:
    def __init__(self, controls, left=False, right=False, jump=False):
        self.controls = controls
        self.left = left
        self.right = right
        self.jump = jump

    def __getitem__(self, key):
        if key == self.controls["left"]:
            return self.left
        if key == self.controls["right"]:
            return self.right
        if key == self.controls["jump"]:
            return self.jump
        return False

def player_is_bot(player_number):
    mode = BOT_MODES[settings["bot_mode"]]
    return mode == "Bots" or mode == f"P{player_number} Bot"

class BotMemory:
    """Per-bot learning memory. Records positions where bad outcomes happened and avoids repeating them."""
    def __init__(self):
        self.bad_zones   = []   # list of (world_x, world_y, weight) — areas that led to being tagged / failing to tag
        self.last_was_it = None
        self.last_pos    = None
        self.frames_as_it   = 0
        self.frames_not_it  = 0
        self.stuck_frames   = 0
        self.last_target_x  = None

    def record_tag_event(self, player, got_tagged):
        """Called when a tag happens. Records where the bot was as a bad zone if it went wrong."""
        config  = BOT_SETTINGS[settings["bot_difficulty"]]
        # Smarter bots analyse and record more precisely; dumber bots rarely learn
        learn_chance = {"Easy": 0.15, "Normal": 0.40, "Challenge": 0.70, "Hard": 0.90, "Impossible": 1.0}
        if random.random() > learn_chance[settings["bot_difficulty"]]:
            return
        weight = 1.0 if got_tagged else 0.5
        self.bad_zones.append((player.rect.centerx, player.rect.centery, weight))
        # Cap memory length — smarter bots remember more
        max_zones = {"Easy": 3, "Normal": 6, "Challenge": 12, "Hard": 20, "Impossible": 30}
        cap = max_zones[settings["bot_difficulty"]]
        if len(self.bad_zones) > cap:
            self.bad_zones.pop(0)

    def bad_zone_penalty(self, x, y):
        """Returns a penalty score for being near a recorded bad zone."""
        penalty = 0.0
        for bx, by, w in self.bad_zones:
            dist = math.hypot(x - bx, y - by)
            if dist < 200:
                penalty += w * (1 - dist / 200) * 80
        return penalty

    def update(self, player):
        """Track how long the bot has been in each state and detect being stuck."""
        if player.is_it:
            self.frames_as_it += 1
            self.frames_not_it = 0
        else:
            self.frames_not_it += 1
            self.frames_as_it = 0

        # Detect being stuck (barely moving for 90 frames)
        if self.last_pos is not None:
            if abs(player.rect.centerx - self.last_pos[0]) < 5:
                self.stuck_frames += 1
            else:
                self.stuck_frames = max(0, self.stuck_frames - 3)
        self.last_pos = (player.rect.centerx, player.rect.centery)


# Per-player bot memory instances (keyed by player object id, reset each game)
_bot_memories = {}

def get_bot_memory(player):
    pid = id(player)
    if pid not in _bot_memories:
        _bot_memories[pid] = BotMemory()
    return _bot_memories[pid]

def reset_bot_memories():
    _bot_memories.clear()


def bot_keys(player, opponent, platforms):
    config = BOT_SETTINGS[settings["bot_difficulty"]]
    reaction = config["reaction"]
    mem = get_bot_memory(player)
    mem.update(player)

    non_floor = platforms[1:]

    # --- notify memory of tag events ---
    if mem.last_was_it is not None and mem.last_was_it != player.is_it:
        # State changed — a tag just happened
        got_tagged = not player.is_it  # we just became not-it = we were tagged
        mem.record_tag_event(player, got_tagged)
    mem.last_was_it = player.is_it

    # --- platform scoring (with bad-zone avoidance) ---
    def platform_score_chase(p):
        hdist  = abs(p.rect.centerx - opponent.rect.centerx)
        vdiff  = player.rect.centery - p.rect.top
        penalty = mem.bad_zone_penalty(p.rect.centerx, p.rect.top)
        return hdist - vdiff * 0.5 + penalty

    def platform_score_flee(p):
        hdist  = abs(p.rect.centerx - opponent.rect.centerx)
        vdiff  = abs(p.rect.top - opponent.rect.centery)
        penalty = mem.bad_zone_penalty(p.rect.centerx, p.rect.top)
        return -(hdist + vdiff * 0.4) + penalty

    # --- powerup seeking ---
    # Both it and not-it bots seek powerups, but prioritise differently
    powerup_target_x = None
    if settings["powerups_enabled"]:
        from_game = getattr(bot_keys, "_powerups", [])
        best_pu   = None
        best_score = float("inf")
        for pu in from_game:
            if pu.collected:
                continue
            # it-bots skip shield and ground_slam (can't use them)
            if pu.ptype in ("shield", "ground_slam") and player.is_it:
                continue
            # not-it bots skip powerups that only help the chaser
            if pu.ptype in ("freeze_tag", "magnet_repulse") and not player.is_it:
                # Still worth grabbing if very close
                dist_bonus = 200
            else:
                dist_bonus = 0
            dist = (abs(pu.rect.centerx - player.rect.centerx)
                    + abs(pu.rect.centery - player.rect.centery) * 0.5
                    - dist_bonus)
            # Smarter bots have longer powerup vision
            vision = {"Easy": 280, "Normal": 420, "Challenge": 580, "Hard": 750, "Impossible": 9999}
            if dist < best_score and dist < vision[settings["bot_difficulty"]]:
                best_score = dist
                best_pu = pu
        if best_pu:
            powerup_target_x = best_pu.rect.centerx

    # --- pick horizontal target ---
    if player.is_it:
        if reaction > 1 and (pygame.time.get_ticks() // max(1, reaction * 35)) % 2 == 0:
            target_x = opponent.rect.centerx - int(opponent.vel_x * reaction * 0.45)
        else:
            target_x = opponent.rect.centerx

        # Divert to a stepping-stone platform if opponent is much higher
        if opponent.rect.centery < player.rect.centery - 80 and non_floor:
            best = min(non_floor, key=platform_score_chase)
            target_x = int(target_x * 0.6 + best.rect.centerx * 0.4)

        # Powerup detour only if it's very close and we're not right on the opponent
        if powerup_target_x is not None and abs(opponent.rect.centerx - player.rect.centerx) > 300:
            target_x = int(target_x * 0.4 + powerup_target_x * 0.6)

    else:
        if powerup_target_x is not None:
            target_x = powerup_target_x
        else:
            target_x = player.rect.centerx + (player.rect.centerx - opponent.rect.centerx)

            if abs(opponent.rect.centerx - player.rect.centerx) < 200 and non_floor:
                best = min(non_floor, key=platform_score_flee)
                target_x = best.rect.centerx

            if player.rect.centerx < 220:
                target_x = WORLD_WIDTH - 260
            elif player.rect.centerx > WORLD_WIDTH - 220:
                target_x = 260

    # Unstuck override — if stuck for too long, pick a random far platform
    if mem.stuck_frames > 90 and non_floor:
        escape = max(non_floor, key=lambda p: abs(p.rect.centerx - player.rect.centerx))
        target_x = escape.rect.centerx
        mem.stuck_frames = 0

    # Apply occasional mistake (dumber bots)
    if random.random() < config["mistake"]:
        target_x = player.rect.centerx - (target_x - player.rect.centerx)

    dx = target_x - player.rect.centerx
    dead_zone = 25 if settings["bot_difficulty"] in ["Hard", "Impossible"] else 45
    left  = dx < -dead_zone
    right = dx > dead_zone

    # --- jumping ---
    blocked_left  = player.rect.left <= 0 or any(
        player.rect.move(-8, 0).colliderect(p.rect) and p.rect.top < player.rect.bottom - 8
        for p in platforms)
    blocked_right = player.rect.right >= WORLD_WIDTH or any(
        player.rect.move(8, 0).colliderect(p.rect) and p.rect.top < player.rect.bottom - 8
        for p in platforms)
    blocked = (left and blocked_left) or (right and blocked_right)

    platform_above = any(
        p.rect.top < player.rect.top - 20
        and abs(p.rect.centerx - player.rect.centerx) < p.rect.width * 0.7
        for p in platforms)

    vertical_gap = opponent.rect.centery < player.rect.centery - config["jump_range"]
    close_gap    = abs(dx) < 110 and opponent.rect.centery < player.rect.centery - 45
    flee_jump    = (not player.is_it and platform_above and
                    ((left and not blocked_left) or (right and not blocked_right)))

    jump = player.on_ground and (vertical_gap or close_gap or blocked or flee_jump)

    nearest_platform_top = min(
        (p.rect.top for p in platforms if p.rect.colliderect(player.rect.inflate(8, 10))),
        default=None)
    if nearest_platform_top is not None and player.rect.bottom > nearest_platform_top + 12:
        jump = True

    return BotKeys(player.controls, left=left, right=right, jump=jump)
def enabled_powerup_types():
    if not settings["powerups_enabled"]:
        return []
    return [ptype for ptype in POWERUP_TYPES
            if settings["enabled_powerups"].get(ptype, False)]

def powerup_spawn_frames():
    return max(1, int((POWERUP_SPAWN_SECS / settings["powerup_spawn_speed"]) * FPS))

def powerup_label(ptype, short=False):
    labels = POWERUP_SHORT_LABELS if short else POWERUP_LABELS
    return labels[ptype]

def next_powerup_type():
    global POWERUP_SPAWN_BAG
    enabled = enabled_powerup_types()
    if not enabled:
        return None
    if not POWERUP_SPAWN_BAG or any(ptype not in enabled for ptype in POWERUP_SPAWN_BAG):
        POWERUP_SPAWN_BAG = enabled.copy()
        random.shuffle(POWERUP_SPAWN_BAG)
        if "jump_boost" in POWERUP_SPAWN_BAG:
            POWERUP_SPAWN_BAG.remove("jump_boost")
            POWERUP_SPAWN_BAG.append("jump_boost")
    return POWERUP_SPAWN_BAG.pop()

def spawn_powerup(platforms):
    """Pick a random non-floor platform that isn't too high and place a powerup on top."""
    ptype = next_powerup_type()
    if ptype is None:
        return None
    # Exclude floor (index 0); only use platforms in the lower ~70 % of the world
    eligible = [p for p in platforms[1:] if p.rect.y >= 700]
    if not eligible:
        eligible = platforms[1:]
    plat = random.choice(eligible)
    margin = 25
    min_x = plat.rect.left  + margin
    max_x = plat.rect.right - margin - POWERUP_SIZE
    x = random.randint(min_x, max_x) if min_x <= max_x else plat.rect.centerx - POWERUP_SIZE // 2
    y = plat.rect.top - POWERUP_SIZE
    return PowerUp(x, y, ptype)

def ability_key_for_player(player_number):
    return pygame.K_RSHIFT if player_number == 1 else pygame.K_e

def other_player(p1, p2, player):
    return p2 if player is p1 else p1

def swap_player_positions(p1, p2):
    p1.rect.x, p2.rect.x = p2.rect.x, p1.rect.x
    p1.rect.y, p2.rect.y = p2.rect.y, p1.rect.y
    p1.vel_x, p2.vel_x = p2.vel_x, p1.vel_x
    p1.vel_y, p2.vel_y = p2.vel_y, p1.vel_y

def activate_freeze(player, target):
    if not player.freezetag_ready:
        return False
    target.freeze_frames = 300
    player.freezetag_ready = False
    return True

def activate_magnet_repulse(player, target):
    if not player.magnet_repulse_ready:
        return False
    player.magnet_repulse_ready = False
    dx = player.rect.centerx - target.rect.centerx
    if dx == 0:
        dx = 1
    if player.is_it:
        target.vel_x = 12 if dx > 0 else -12
    else:
        target.vel_x = -12 if dx > 0 else 12
    target.vel_y = min(target.vel_y, -4)
    return True

def activate_clone_decoy(player, platforms):
    if player.clone_timer <= 0 or player.spawned_clones:
        return False
    player.spawned_clones.append(CloneDecoy(player, 15 * FPS, platforms))
    return True

def activate_ground_slam(player):
    if player.ground_slam_timer <= 0 or player.ground_slam_anim > 0 or player.is_it:
        return False
    if player.ground_slam_rising:
        return False
    if player.on_ground:
        # Hop upward first — the slam fires automatically once vel_y turns positive
        player.ground_slam_rising = True
        player.ground_slam_left_ground = False
        player.vel_y = -18
        player.vel_x *= 0.35
        player.stretch_x, player.stretch_y = 0.65, 1.45
        return True
    # Already airborne — slam down immediately
    player.ground_slam_anim = 34
    player.ground_slam_hit_done = False
    player.vel_y = 24
    player.vel_x *= 0.35
    player.stretch_x, player.stretch_y = 0.65, 1.45
    return True

def activate_player_ability(player, target, platforms):
    if activate_freeze(player, target):
        return True
    if activate_magnet_repulse(player, target):
        return True
    if activate_clone_decoy(player, platforms):
        return True
    return activate_ground_slam(player)

def update_clones(owner, target):
    for clone in list(owner.spawned_clones):
        clone.update()
        if clone.expired() or clone.rect.colliderect(target.rect):
            owner.spawned_clones.remove(clone)

def apply_ground_slam_hits(slammer, target):
    if slammer.ground_slam_anim <= 0 or slammer.ground_slam_hit_done or not slammer.on_ground:
        return
    # Trigger shockwave animation on landing
    slammer.slam_shockwave_max = 220
    slammer.slam_shockwave_r   = 8
    slammer.slam_shockwave_alpha = 200
    slammer.stretch_x, slammer.stretch_y = 1.55, 0.55   # squash on impact
    hitbox = slammer.rect.inflate(260, 90)
    hitbox.y -= 35
    if hitbox.colliderect(target.rect):
        direction = 1 if target.rect.centerx >= slammer.rect.centerx else -1
        target.vel_x += 15 * direction
        target.vel_y = min(target.vel_y, -12)
    slammer.ground_slam_hit_done = True

def draw_powerup_hud(surface, player, base_x, base_y, align_right=False):
    """Render active-powerup timers for one player in the corner of the screen."""
    active = [(pt, fr) for pt, fr in player.active_powerups.items()
              if POWERUP_DURATION[pt] > 0]
    if player.clone_timer > 0:
        active.append(("clone_decoy", player.clone_timer))
    if player.ground_slam_timer > 0:
        active.append(("ground_slam", player.ground_slam_timer))
    if player.freezetag_ready:
        active.append(("freeze_tag", 1))
    if player.magnet_repulse_ready:
        active.append(("magnet_repulse", 1))
    bar_w = 140
    row_h = 30
    for i, (ptype, frames) in enumerate(active):
        duration = POWERUP_DURATION[ptype]
        col      = POWERUP_COLOURS[ptype]
        label    = powerup_label(ptype, short=WIDTH < 1050)
        bx = (base_x - bar_w) if align_right else base_x
        by = base_y + i * (row_h + 5)

        # Dark backing
        bg = pygame.Surface((bar_w + 4, row_h + 4), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 140))
        surface.blit(bg, (bx - 2, by - 2))

        # Filled portion shrinks as time runs out
        ratio = 1 if duration <= 0 else frames / duration
        pygame.draw.rect(surface, col, (bx, by, int(bar_w * ratio), row_h), border_radius=7)
        # Outline
        pygame.draw.rect(surface, col, (bx, by, bar_w, row_h), width=2, border_radius=7)

        # Label + remaining seconds
        text = f"{label}  READY" if duration <= 0 else f"{label}  {math.ceil(frames / FPS)}s"
        if TINY_FONT.size(text)[0] > bar_w - 12:
            text = f"{powerup_label(ptype, short=True)}  {'RDY' if duration <= 0 else str(math.ceil(frames / FPS)) + 's'}"
        tw, th = TINY_FONT.size(text)
        text_x = bx + (bar_w - tw) // 2
        text_y = by + (row_h - th) // 2
        fill_right = bx + int(bar_w * ratio)

        for char in text:
            char_w, _ = TINY_FONT.size(char)
            if char != " ":
                char_colour = BLACK if text_x + char_w / 2 <= fill_right else WHITE
                surface.blit(TINY_FONT.render(char, True, char_colour), (text_x, text_y))
            text_x += char_w

# =========================================================
# CLASSES
# =========================================================
class Platform:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)

    def draw(self, surface):
        x, y = world_to_screen(self.rect.x, self.rect.y)
        w = self.rect.width  * camera_zoom
        h = self.rect.height * camera_zoom
        radius = int(12 * camera_zoom)
        shadow = pygame.Surface((int(w + 18 * camera_zoom), int(h + 18 * camera_zoom)), pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0, 0, 0, 80), shadow.get_rect(), border_radius=radius)
        surface.blit(shadow, (int(x + 6 * camera_zoom), int(y + 8 * camera_zoom)))

        pygame.draw.rect(surface, (82, 48, 132), (x, y, w, h), border_radius=radius)
        pygame.draw.rect(surface, (150, 85, 205), (x, y, w, h * 0.55), border_radius=radius)
        pygame.draw.rect(surface, (232, 170, 255), (x, y, w, max(4, int(8 * camera_zoom))),
                         border_radius=radius)
        pygame.draw.line(surface, (55, 25, 95), (x + radius, y + h - 2), (x + w - radius, y + h - 2),
                         max(1, int(3 * camera_zoom)))


class Bush:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x - 40, y - 30, 80, 60)

    def draw(self, surface):
        x, y = world_to_screen(self.rect.centerx, self.rect.centery)
        r = 35 * camera_zoom
        pygame.draw.ellipse(surface, (0, 0, 0, 75),
                            (int(x - r), int(y + r * 0.35), int(r * 2), int(r * 0.5)))
        pygame.draw.circle(surface, (28, 120, 60),  (int(x + 14 * camera_zoom), int(y + 7 * camera_zoom)), int(r * 0.9))
        pygame.draw.circle(surface, (40, 170, 70),  (int(x), int(y)), int(r))
        pygame.draw.circle(surface, (70, 230, 120), (int(x - 20 * camera_zoom), int(y)),
                           int(r * 0.8))
        pygame.draw.circle(surface, (120, 255, 160), (int(x - 30 * camera_zoom), int(y - 13 * camera_zoom)),
                           int(r * 0.28))


class Portal:
    def __init__(self, x, y, colour):
        self.rect  = pygame.Rect(x, y, 70, 100)
        self.angle = 0
        self.colour = colour

    def draw(self, surface):
        self.angle += 0.05
        pulse = math.sin(self.angle) * 8
        x, y  = world_to_screen(self.rect.x - pulse / 2, self.rect.y - pulse / 2)
        w     = (self.rect.width  + pulse) * camera_zoom
        h     = (self.rect.height + pulse) * camera_zoom
        glow = pygame.Surface((int(w + 42 * camera_zoom), int(h + 42 * camera_zoom)), pygame.SRCALPHA)
        glow_colour = (*self.colour, 75)
        core_colour = tuple(max(0, int(c * 0.36)) for c in self.colour)
        inner_colour = tuple(min(255, int(c * 1.18 + 35)) for c in self.colour)
        pygame.draw.ellipse(glow, glow_colour, glow.get_rect())
        surface.blit(glow, (int(x - 21 * camera_zoom), int(y - 21 * camera_zoom)))
        pygame.draw.ellipse(surface, core_colour, (x, y, w, h))
        pygame.draw.ellipse(surface, inner_colour, (x + w * 0.16, y + h * 0.1, w * 0.68, h * 0.8))
        pygame.draw.ellipse(surface, WHITE, (x, y, w, h), max(2, int(4 * camera_zoom)))


class CloneDecoy:
    def __init__(self, owner, lifetime, platforms):
        self.owner = owner
        self.rect = owner.rect.copy()
        self.lifetime = lifetime
        self.bob_t = random.uniform(0, math.pi * 2)
        self.vel_x = random.choice([-4.5, 4.5])
        self.vel_y = 0
        self.on_ground = False
        self.move_timer = 0
        self.platforms = platforms

    def update(self):
        self.lifetime -= 1
        self.bob_t += 0.05
        self.move_timer -= 1
        if self.move_timer <= 0:
            self.move_timer = random.randint(25, 70)
            self.vel_x = random.choice([-5.0, -3.5, 3.5, 5.0])
            if self.on_ground and random.random() < 0.65:
                self.vel_y = JUMP_POWER * random.uniform(0.8, 1.05)

        self.rect.x += int(self.vel_x)
        if self.rect.left < 0:
            self.rect.left = 0
            self.vel_x = abs(self.vel_x)
        if self.rect.right > WORLD_WIDTH:
            self.rect.right = WORLD_WIDTH
            self.vel_x = -abs(self.vel_x)

        self.vel_y += GRAVITY
        self.rect.y += int(self.vel_y)
        self.on_ground = False
        for p in self.platforms:
            if self.rect.colliderect(p.rect) and self.vel_y > 0 and self.rect.bottom <= p.rect.bottom:
                self.rect.bottom = p.rect.top
                self.vel_y = 0
                self.on_ground = True

        # Keep clone within the current camera view (world coords)
        view_w = WIDTH / camera_zoom
        view_h = HEIGHT / camera_zoom
        min_x = int(camera_x)
        max_x = int(camera_x + view_w - PLAYER_SIZE)
        min_y = int(camera_y)
        max_y = int(camera_y + view_h - PLAYER_SIZE)
        if self.rect.left < min_x:
            self.rect.left = min_x
            self.vel_x = abs(self.vel_x)
        if self.rect.right > max_x + PLAYER_SIZE:
            self.rect.right = max_x + PLAYER_SIZE
            self.vel_x = -abs(self.vel_x)
        if self.rect.top < min_y:
            self.rect.top = min_y
            self.vel_y = 0
        if self.rect.bottom > max_y + PLAYER_SIZE:
            self.rect.bottom = max_y + PLAYER_SIZE
            self.vel_y = 0

    def expired(self):
        return self.lifetime <= 0

    def draw(self, surface):
        o = self.owner
        sx, sy = world_to_screen(self.rect.x, self.rect.y)
        sw = PLAYER_SIZE * camera_zoom
        sh = PLAYER_SIZE * camera_zoom
        draw_x = sx
        draw_y = sy
        rect = pygame.Rect(draw_x, draw_y, sw, sh)

        # "it" outline (mirrors owner)
        if o.is_it:
            pygame.draw.rect(surface, WHITE,
                             rect.inflate(15 * camera_zoom, 15 * camera_zoom),
                             border_radius=int(15 * camera_zoom), width=3)

        # Body — same colour as owner
        pygame.draw.rect(surface, o.colour, rect, border_radius=int(10 * camera_zoom))

        # Highlight sheen
        highlight = rect.inflate(int(-sw * 0.22), int(-sh * 0.32))
        highlight.height = max(3, int(sh * 0.18))
        highlight.y = int(draw_y + sh * 0.12)
        shine = pygame.Surface((highlight.width, highlight.height), pygame.SRCALPHA)
        pygame.draw.rect(shine, (255, 255, 255, 65), shine.get_rect(),
                         border_radius=int(8 * camera_zoom))
        surface.blit(shine, highlight.topleft)

        # Eyes + smile
        pygame.draw.circle(surface, WHITE,
                           (int(draw_x + sw * 0.3), int(draw_y + sh * 0.35)),
                           int(5 * camera_zoom))
        pygame.draw.circle(surface, WHITE,
                           (int(draw_x + sw * 0.7), int(draw_y + sh * 0.35)),
                           int(5 * camera_zoom))
        pygame.draw.arc(surface, (20, 20, 20),
                        (draw_x + sw * 0.25, draw_y + sh * 0.45, sw * 0.5, sh * 0.3),
                        3.14, 0, int(3 * camera_zoom))

        # Subtle shimmer border so it's distinguishable up close
        shimmer_alpha = int(130 + math.sin(self.bob_t * 2) * 60)
        border = pygame.Surface((int(sw), int(sh)), pygame.SRCALPHA)
        pygame.draw.rect(border, (200, 240, 255, shimmer_alpha), (0, 0, int(sw), int(sh)),
                         width=max(2, int(3 * camera_zoom)),
                         border_radius=int(10 * camera_zoom))
        surface.blit(border, (int(draw_x), int(draw_y)))

# ---------------------------------------------------------
class PowerUp:
    """A collectible that sits on top of a platform and bobs gently."""

    def __init__(self, x, y, ptype):
        self.rect      = pygame.Rect(x, y, POWERUP_SIZE, POWERUP_SIZE)
        self.ptype     = ptype
        self.collected = False
        self.bob_t     = random.uniform(0, math.pi * 2)   # phase offset for bob

    def update(self):
        self.bob_t += 0.07

    def draw(self, surface):
        if self.collected:
            return

        bob      = math.sin(self.bob_t) * 7
        sx, sy   = world_to_screen(self.rect.x, self.rect.y + bob)
        s        = POWERUP_SIZE * camera_zoom
        col      = POWERUP_COLOURS[self.ptype]
        cx_s     = int(sx + s / 2)
        cy_s     = int(sy + s / 2)
        r        = int(s * 0.50)

        # Soft glow
        glow_r = int(r * 1.9)
        glow   = pygame.Surface((glow_r * 2 + 2, glow_r * 2 + 2), pygame.SRCALPHA)
        for gr in range(glow_r, r, -4):
            alpha = max(0, int(55 - (gr - r) * 3.5))
            pygame.draw.circle(glow, (*col, alpha), (glow_r + 1, glow_r + 1), gr)
        surface.blit(glow, (cx_s - glow_r - 1, cy_s - glow_r - 1))

        # Main filled circle
        pygame.draw.circle(surface, col,   (cx_s, cy_s), r)
        pygame.draw.circle(surface, WHITE, (cx_s, cy_s), r, max(2, int(2.5 * camera_zoom)))

        # Icon drawn on top
        self._draw_icon(surface, cx_s, cy_s, int(r * 0.58))

    # ----------------------------------------------------------
    def _draw_icon(self, surface, cx, cy, ir):
        col = WHITE
        lw  = max(2, int(2.5 * camera_zoom))

        if self.ptype == "speed":
            # ⚡ Lightning bolt
            pts = [
                (cx + ir * 0.18,  cy - ir),
                (cx - ir * 0.18,  cy - ir * 0.05),
                (cx + ir * 0.28,  cy - ir * 0.05),
                (cx - ir * 0.18,  cy + ir),
                (cx + ir * 0.18,  cy + ir * 0.05),
                (cx - ir * 0.28,  cy + ir * 0.05),
            ]
            pygame.draw.polygon(surface, col, [(int(x), int(y)) for x, y in pts])

        elif self.ptype == "jump_boost":
            # ↑ Upward arrow
            pts = [
                (cx,              cy - ir),
                (cx + ir * 0.65,  cy - ir * 0.05),
                (cx + ir * 0.28,  cy - ir * 0.05),
                (cx + ir * 0.28,  cy + ir),
                (cx - ir * 0.28,  cy + ir),
                (cx - ir * 0.28,  cy - ir * 0.05),
                (cx - ir * 0.65,  cy - ir * 0.05),
            ]
            pygame.draw.polygon(surface, col, [(int(x), int(y)) for x, y in pts])

        elif self.ptype == "invisibility":
            # 👁 Eye shape with a diagonal slash
            eye_pts = [
                (int(cx + ir * 0.95 * math.cos(math.radians(a))),
                 int(cy + ir * 0.52 * math.sin(math.radians(a))))
                for a in range(0, 360, 12)
            ]
            pygame.draw.polygon(surface, col, eye_pts)
            # Pupil (hollow — filled in the powerup colour)
            pygame.draw.circle(surface, POWERUP_COLOURS["invisibility"],
                               (cx, cy), int(ir * 0.28))
            # Slash
            pygame.draw.line(surface, col,
                             (int(cx - ir * 0.8), int(cy + ir * 0.8)),
                             (int(cx + ir * 0.8), int(cy - ir * 0.8)),
                             max(2, int(3 * camera_zoom)))

        elif self.ptype == "shield":
            # 🛡 Classic shield silhouette
            pts = [
                (cx,             cy - ir),
                (cx + ir * 0.78, cy - ir * 0.52),
                (cx + ir * 0.78, cy + ir * 0.12),
                (cx,             cy + ir),
                (cx - ir * 0.78, cy + ir * 0.12),
                (cx - ir * 0.78, cy - ir * 0.52),
            ]
            ipts = [(int(x), int(y)) for x, y in pts]
            pygame.draw.polygon(surface, col, ipts)
            # Hollow inner shield in powerup colour (3-D feel)
            inner = [(int(cx + (px - cx) * 0.58), int(cy + (py - cy) * 0.58))
                     for px, py in pts]
            pygame.draw.polygon(surface, POWERUP_COLOURS["shield"], inner)

        elif self.ptype == "teleport":
            # ★ Five-pointed star
            outer_r = ir
            inner_r = int(ir * 0.42)
            pts = []
            for i in range(10):
                angle = math.radians(i * 36 - 90)
                rad   = outer_r if i % 2 == 0 else inner_r
                pts.append((int(cx + rad * math.cos(angle)),
                             int(cy + rad * math.sin(angle))))
            pygame.draw.polygon(surface, col, pts)


        elif self.ptype == "freeze_tag":
            pygame.draw.circle(surface, col, (cx, cy), ir, 3)
            pygame.draw.line(surface, col, (cx - ir, cy), (cx + ir, cy), 3)
            pygame.draw.line(surface, col, (cx, cy - ir), (cx, cy + ir), 3)

        elif self.ptype == "clone_decoy":
            pygame.draw.rect(surface, col, (cx - ir, cy - ir, ir * 2, ir * 2), 3, border_radius=5)
            pygame.draw.circle(surface, col, (cx - ir // 2, cy - ir // 3), 2)
            pygame.draw.circle(surface, col, (cx + ir // 2, cy - ir // 3), 2)

        elif self.ptype == "magnet_repulse":
            pygame.draw.arc(surface, col, (cx - ir, cy - ir, ir * 2, ir * 2), math.pi / 6, math.pi * 5 / 6, 3)
            pygame.draw.arc(surface, col, (cx - ir, cy - ir, ir * 2, ir * 2), -math.pi * 5 / 6, -math.pi / 6, 3)

        elif self.ptype == "swap_places":
            pygame.draw.polygon(surface, col, [(cx - ir, cy), (cx - 2, cy - ir), (cx - 2, cy - 4)])
            pygame.draw.polygon(surface, col, [(cx + ir, cy), (cx + 2, cy + ir), (cx + 2, cy + 4)])
            pygame.draw.line(surface, col, (cx - ir, cy), (cx + ir, cy), 3)

        elif self.ptype == "ground_slam":
            pygame.draw.line(surface, col, (cx, cy - ir), (cx, cy + ir), 4)
            pygame.draw.polygon(surface, col, [(cx - ir, cy + ir // 4), (cx + ir, cy + ir // 4), (cx, cy + ir)])

def draw_powerup_badge(surface, ptype, cx, cy, radius=17):
    col = POWERUP_COLOURS[ptype]
    pygame.draw.circle(surface, col, (cx, cy), radius)
    pygame.draw.circle(surface, WHITE, (cx, cy), radius, 2)
    PowerUp(0, 0, ptype)._draw_icon(surface, cx, cy, int(radius * 0.58))


# ---------------------------------------------------------
class Player:
    def __init__(self, x, y, colour, controls, name):
        self.rect          = pygame.Rect(x, y, PLAYER_SIZE, PLAYER_SIZE)
        self.colour        = colour
        self.controls      = controls
        self.name          = name
        self.vel_x         = 0
        self.vel_y         = 0
        self.on_ground     = False
        self.jump_count    = 0
        self.jump_held     = False
        self.is_it         = False
        self.tag_cooldown  = 0
        self.hidden        = False
        self.last_portal   = None
        self.stretch_x     = 1.0
        self.stretch_y     = 1.0
        self.bot_speed_mult = 1.0
        # ---- powerup state ----
        self.active_powerups = {}   # {ptype: frames_remaining}
        self.freeze_frames = 0
        self.pull_frames = 0
        self.pull_target = None
        self.clone_timer = 0
        self.clone_spawn_held = False
        self.ground_slam_timer = 0
        self.ground_slam_anim = 0
        self.ground_slam_held = False
        self.ground_slam_hit_done = False
        self.spawned_clones = []
        self.freezetag_ready = False
        self.magnet_repulse_ready = False
        self.ground_slam_ready = False
        self.ground_slam_rising = False   # True during the hop-up phase
        self.ground_slam_left_ground = False  # True once hop has lifted off
        # shockwave animation on landing
        self.slam_shockwave_r  = 0      # current radius (0 = inactive)
        self.slam_shockwave_max = 0     # max radius this slam
        self.slam_shockwave_alpha = 0   # current alpha

    # ------ powerup helpers -----------------------------------
    def has(self, ptype):
        return ptype in self.active_powerups

    def apply_powerup(self, ptype):
        duration = POWERUP_DURATION[ptype]
        if duration > 0:
            self.active_powerups[ptype] = duration
        # teleport is handled externally (needs platform list)

    def give_instant_powerup(self, ptype):
        if ptype == "freeze_tag":
            self.freezetag_ready = True
        elif ptype == "magnet_repulse":
            self.magnet_repulse_ready = True
        elif ptype == "swap_places":
            return "swap_places"

    def _tick_powerups(self):
        for pt in list(self.active_powerups):
            self.active_powerups[pt] -= 1
            if self.active_powerups[pt] <= 0:
                del self.active_powerups[pt]
        if self.freeze_frames > 0:
            self.freeze_frames -= 1
        if self.pull_frames > 0:
            self.pull_frames -= 1
            if self.pull_frames <= 0:
                self.pull_target = None
        if self.clone_timer > 0:
            self.clone_timer -= 1
        if self.ground_slam_timer > 0:
            self.ground_slam_timer -= 1
        if self.ground_slam_rising:
            if self.ground_slam_left_ground and self.vel_y >= 0:
                # Apex reached — now slam down
                self.ground_slam_rising = False
                self.ground_slam_left_ground = False
                self.ground_slam_anim = 34
                self.ground_slam_hit_done = False
                self.vel_y = 24
                self.stretch_x, self.stretch_y = 0.65, 1.45
            elif not self.on_ground:
                self.ground_slam_left_ground = True
        if self.ground_slam_anim > 0:
            self.ground_slam_anim -= 1
        if self.slam_shockwave_r > 0:
            self.slam_shockwave_r   += 9
            self.slam_shockwave_alpha = max(0, int(200 * (1 - self.slam_shockwave_r / self.slam_shockwave_max)))
            if self.slam_shockwave_r >= self.slam_shockwave_max:
                self.slam_shockwave_r = 0

    # ----------------------------------------------------------
    def update(self, platforms, keys):
        self._tick_powerups()

        if self.freeze_frames > 0:
            self.vel_x *= 0.8
            self.vel_y *= 0.8
            self.stretch_x += (1.0 - self.stretch_x) * 0.15
            self.stretch_y += (1.0 - self.stretch_y) * 0.15
            if self.tag_cooldown > 0:
                self.tag_cooldown -= 1
            return

        speed_mult = (2.0 if self.has("speed") else 1.0) * self.bot_speed_mult * (1.1 if self.is_it else 1.0)
        target_vel_x = 0
        if keys[self.controls["left"]]:  target_vel_x -= MAX_SPEED * speed_mult
        if keys[self.controls["right"]]: target_vel_x += MAX_SPEED * speed_mult

        if target_vel_x != 0:
            self.vel_x += (target_vel_x - self.vel_x) * ACCEL
        else:
            self.vel_x *= (1 - FRICTION)

        self.rect.x += int(self.vel_x)

        # --- jumping ---
        jump_power = JUMP_POWER * (JUMP_BOOST_MULTIPLIER if self.has("jump_boost") else 1.0)
        if keys[self.controls["jump"]]:
            if not self.jump_held:
                if self.on_ground or (settings["double_jump"] and self.jump_count < 2):
                    self.vel_y = jump_power
                    self.jump_count += 1
                    self.stretch_x, self.stretch_y = 0.7, 1.4
            self.jump_held = True
        else:
            self.jump_held = False

        self.vel_y += GRAVITY
        self.rect.y += int(self.vel_y)

        was_on_ground = self.on_ground
        self.on_ground = False
        for p in platforms:
            if self.rect.colliderect(p.rect):
                if self.vel_y > 0 and self.rect.bottom <= p.rect.bottom:
                    self.rect.bottom = p.rect.top
                    self.vel_y       = 0
                    self.on_ground   = True
                    self.jump_count  = 0
                    if not was_on_ground:
                        self.stretch_x, self.stretch_y = 1.0, 1.0

        if self.rect.left  < 0:           self.rect.left  = 0;           self.vel_x = 0
        if self.rect.right > WORLD_WIDTH:  self.rect.right = WORLD_WIDTH; self.vel_x = 0

        self.stretch_x += (1.0 - self.stretch_x) * 0.15
        self.stretch_y += (1.0 - self.stretch_y) * 0.15
        if self.tag_cooldown > 0:
            self.tag_cooldown -= 1

    # ----------------------------------------------------------
    def draw(self, surface):
        sx, sy = world_to_screen(self.rect.x, self.rect.y)
        sw = PLAYER_SIZE * self.stretch_x * camera_zoom
        sh = PLAYER_SIZE * self.stretch_y * camera_zoom
        draw_x = sx - (sw - PLAYER_SIZE * camera_zoom) / 2
        draw_y = sy - (sh - PLAYER_SIZE * camera_zoom)
        rect   = pygame.Rect(draw_x, draw_y, sw, sh)

        # --- shield bubble ---
        if self.has("shield"):
            shield_frames = self.active_powerups.get("shield", POWERUP_DURATION["shield"])
            pulse = 1 + math.sin(pygame.time.get_ticks() * 0.009) * 0.05
            sr = int(((PLAYER_SIZE * 0.78) * camera_zoom + 18) * pulse)
            scx = int(sx + PLAYER_SIZE * camera_zoom / 2)
            scy = int(sy + PLAYER_SIZE * camera_zoom / 2)
            bubble = pygame.Surface((sr * 2 + 12, sr * 2 + 12), pygame.SRCALPHA)
            center = (sr + 6, sr + 6)
            ratio = shield_frames / POWERUP_DURATION["shield"]

            for ring in range(4):
                ring_r = sr - ring * max(3, int(4 * camera_zoom))
                alpha = max(20, 62 - ring * 12)
                pygame.draw.circle(bubble, (50, 255, 180, alpha), center, ring_r)

            edge = max(2, int(3 * camera_zoom))
            pygame.draw.circle(bubble, (215, 255, 245, 235), center, sr, edge)
            pygame.draw.circle(bubble, (45, 255, 170, 190), center, int(sr * 0.86), edge)

            arc_box = pygame.Rect(center[0] - sr, center[1] - sr, sr * 2, sr * 2)
            pygame.draw.arc(bubble, (255, 255, 255, 210), arc_box,
                            math.radians(-130), math.radians(-35), max(2, int(4 * camera_zoom)))

            shield_pts = [
                (center[0], center[1] - int(sr * 0.55)),
                (center[0] + int(sr * 0.38), center[1] - int(sr * 0.32)),
                (center[0] + int(sr * 0.34), center[1] + int(sr * 0.12)),
                (center[0], center[1] + int(sr * 0.54)),
                (center[0] - int(sr * 0.34), center[1] + int(sr * 0.12)),
                (center[0] - int(sr * 0.38), center[1] - int(sr * 0.32)),
            ]
            pygame.draw.polygon(bubble, (255, 255, 255, 80), shield_pts)
            pygame.draw.polygon(bubble, (50, 255, 180, 150), shield_pts, max(2, int(2 * camera_zoom)))

            if ratio < 0.25:
                pygame.draw.circle(bubble, (255, 240, 90, 170), center, sr, max(2, int(2 * camera_zoom)))

            surface.blit(bubble, (scx - sr - 6, scy - sr - 6))

        # --- "it" outline ---
        if self.is_it:
            pygame.draw.rect(surface, WHITE,
                             rect.inflate(15 * camera_zoom, 15 * camera_zoom),
                             border_radius=int(15 * camera_zoom), width=3)

        # --- body ---
        pygame.draw.rect(surface, self.colour, rect, border_radius=int(10 * camera_zoom))
        highlight = rect.inflate(int(-sw * 0.22), int(-sh * 0.32))
        highlight.height = max(3, int(sh * 0.18))
        highlight.y = int(draw_y + sh * 0.12)
        shine = pygame.Surface((highlight.width, highlight.height), pygame.SRCALPHA)
        pygame.draw.rect(shine, (255, 255, 255, 65), shine.get_rect(),
                         border_radius=int(8 * camera_zoom))
        surface.blit(shine, highlight.topleft)

        # --- speed trail ---
        if self.has("speed") and abs(self.vel_x) > 2:
            trail_dir = -1 if self.vel_x > 0 else 1
            for t in range(1, 4):
                tx = draw_x + trail_dir * t * 12 * camera_zoom
                alpha = 120 - t * 35
                trail = pygame.Surface((int(sw), int(sh)), pygame.SRCALPHA)
                pygame.draw.rect(trail, (*self.colour, alpha),
                                 (0, 0, int(sw), int(sh)),
                                 border_radius=int(10 * camera_zoom))
                surface.blit(trail, (int(tx), int(draw_y)))

        # --- ground slam shockwave ring ---
        if self.slam_shockwave_r > 0:
            sr  = int(self.slam_shockwave_r * camera_zoom)
            scx = int(sx + PLAYER_SIZE * camera_zoom / 2)
            scy = int(sy + PLAYER_SIZE * camera_zoom)   # bottom of player
            if sr > 2:
                # Outer fading ring
                ring_surf = pygame.Surface((sr * 2 + 8, sr * 2 + 8), pygame.SRCALPHA)
                ring_col  = (90, 170, 255, self.slam_shockwave_alpha)
                inner_col = (200, 230, 255, max(0, self.slam_shockwave_alpha - 60))
                pygame.draw.ellipse(ring_surf, ring_col,
                                    (4, sr // 2 + 4, (sr - 2) * 2, sr // 2),
                                    max(2, int(4 * camera_zoom)))
                pygame.draw.ellipse(ring_surf, inner_col,
                                    (sr // 2 + 4, sr // 2 + 6, sr, sr // 4),
                                    max(1, int(2 * camera_zoom)))
                surface.blit(ring_surf, (scx - sr - 4, scy - sr // 4 - 4))

                # Impact flash particles at ground level (4 streaks)
                streak_alpha = min(255, self.slam_shockwave_alpha + 40)
                streak_len   = max(4, int(sr * 0.55))
                for angle_deg in (0, 90, 180, 270):
                    rad   = math.radians(angle_deg)
                    x1    = scx + int(math.cos(rad) * sr * 0.35)
                    x2    = scx + int(math.cos(rad) * (sr * 0.35 + streak_len))
                    # Flatten to ground plane (y barely changes)
                    y_off = int(math.sin(rad) * sr * 0.10)
                    streak_surf = pygame.Surface((abs(x2 - x1) + 4, 8), pygame.SRCALPHA)
                    streak_surf.fill((200, 230, 255, streak_alpha))
                    surface.blit(streak_surf, (min(x1, x2) - 2, scy + y_off - 4))

        # --- eyes + smile ---
        pygame.draw.circle(surface, WHITE,
                           (int(draw_x + sw * 0.3), int(draw_y + sh * 0.35)),
                           int(5 * camera_zoom))
        pygame.draw.circle(surface, WHITE,
                           (int(draw_x + sw * 0.7), int(draw_y + sh * 0.35)),
                           int(5 * camera_zoom))
        pygame.draw.arc(surface, BLACK,
                        (draw_x + sw * 0.25, draw_y + sh * 0.45, sw * 0.5, sh * 0.3),
                        3.14, 0, int(3 * camera_zoom))

        # --- ice block (frozen) ---
        if self.freeze_frames > 0:
            pad   = int(8 * camera_zoom)
            ix    = int(draw_x - pad)
            iy    = int(draw_y - pad)
            iw    = int(sw + pad * 2)
            ih    = int(sh + pad * 2)
            # Fading out in the last 60 frames
            fade  = min(1.0, self.freeze_frames / 60)
            base_alpha = int(195 * fade)

            ice = pygame.Surface((iw, ih), pygame.SRCALPHA)
            # Main ice body
            pygame.draw.rect(ice, (140, 210, 255, base_alpha), (0, 0, iw, ih),
                             border_radius=int(10 * camera_zoom))
            # Inner lighter fill
            pygame.draw.rect(ice, (200, 240, 255, int(80 * fade)), (0, 0, iw, ih),
                             border_radius=int(10 * camera_zoom))
            # Crack lines
            lw = max(1, int(2 * camera_zoom))
            crack_col = (255, 255, 255, int(160 * fade))
            pygame.draw.line(ice, crack_col, (int(iw * 0.35), int(ih * 0.12)),
                             (int(iw * 0.22), int(ih * 0.55)), lw)
            pygame.draw.line(ice, crack_col, (int(iw * 0.22), int(ih * 0.55)),
                             (int(iw * 0.38), int(ih * 0.78)), lw)
            pygame.draw.line(ice, crack_col, (int(iw * 0.62), int(ih * 0.20)),
                             (int(iw * 0.75), int(ih * 0.60)), lw)
            # Highlight sheen top-left
            pygame.draw.line(ice, (255, 255, 255, int(210 * fade)),
                             (int(iw * 0.12), int(ih * 0.08)),
                             (int(iw * 0.42), int(ih * 0.32)),
                             max(2, int(4 * camera_zoom)))
            # Outer border
            pygame.draw.rect(ice, (180, 235, 255, int(230 * fade)), (0, 0, iw, ih),
                             width=max(2, int(3 * camera_zoom)),
                             border_radius=int(10 * camera_zoom))
            surface.blit(ice, (ix, iy))

            # Countdown seconds remaining (shows last 3 s)
            secs_left = math.ceil(self.freeze_frames / FPS)
            if secs_left <= 3:
                count_surf = BIG_FONT.render(str(secs_left), True, (220, 245, 255))
                cx_count   = ix + iw // 2 - count_surf.get_width() // 2
                cy_count   = iy - count_surf.get_height() - int(4 * camera_zoom)
                surface.blit(count_surf, (cx_count, cy_count))

    def draw_ghost(self, surface):
        """Very faint silhouette shown while the player is invisible."""
        sx, sy = world_to_screen(self.rect.x, self.rect.y)
        s      = int(PLAYER_SIZE * camera_zoom)
        ghost  = pygame.Surface((s, s), pygame.SRCALPHA)
        pygame.draw.rect(ghost, (*self.colour, 35), (0, 0, s, s),
                         border_radius=int(10 * camera_zoom))
        surface.blit(ghost, (int(sx), int(sy)))


# =========================================================
# GAME LOOPS
# =========================================================
def powerup_settings_menu():
    global POWERUP_SPAWN_BAG
    idx = 0

    while True:
        draw_gradient(screen, (70, 200, 230), (245, 105, 175))
        draw_world_backdrop(screen, MAPS[settings["map_index"]])
        draw_panel(screen, pygame.Rect(WIDTH // 2 - 390, 38, 780, 645),
                   fill=(8, 16, 34, 165), border=(255, 255, 255, 95))
        title_rect = pygame.Rect(WIDTH // 2 - 340, 48, 680, 72)
        draw_text_fit(screen, "POWERUPS", TITLE_FONT, WHITE, title_rect)

        speed_label = f"{settings['powerup_spawn_speed']:g}x"
        menu_items = [
            f"Powerups: {'ON' if settings['powerups_enabled'] else 'OFF'}",
            f"Spawn Speed: {speed_label}",
        ]
        menu_items.extend(
            f"{powerup_label(ptype, short=WIDTH < 1000)}: {'ON' if settings['enabled_powerups'][ptype] else 'OFF'}"
            for ptype in POWERUP_TYPES
        )
        menu_items.append("DONE")

        for i, item in enumerate(menu_items):
            y = 126 + i * 42
            selected = i == idx
            row_rect = pygame.Rect(WIDTH // 2 - 340, y - 8, 680, 38)
            if selected:
                draw_panel(screen, row_rect, fill=(255, 255, 255, 55), border=(255, 245, 120, 210))
                pygame.draw.circle(screen, YELLOW, (row_rect.left + 28, row_rect.centery), 8)
            else:
                pygame.draw.rect(screen, (0, 0, 0, 40), row_rect, border_radius=14)

            colour = YELLOW if selected else WHITE
            if 2 <= i < 2 + len(POWERUP_TYPES):
                draw_powerup_badge(screen, POWERUP_TYPES[i - 2], row_rect.left + 60, row_rect.centery)
                text_rect = pygame.Rect(row_rect.left + 92, row_rect.top,
                                        row_rect.width - 112, row_rect.height)
                draw_text_fit(screen, item, BIG_FONT, colour, text_rect)
            else:
                draw_text_fit(screen, item, BIG_FONT, colour, row_rect)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.VIDEORESIZE:
                resize_window(event.w, event.h)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    idx = (idx - 1) % len(menu_items)
                if event.key == pygame.K_DOWN:
                    idx = (idx + 1) % len(menu_items)

                if event.key in [pygame.K_LEFT, pygame.K_RIGHT, pygame.K_RETURN]:
                    if idx == 0:
                        settings["powerups_enabled"] = not settings["powerups_enabled"]
                        POWERUP_SPAWN_BAG = []


                    elif idx == 1:
                        step = 1 if event.key != pygame.K_LEFT else -1
                        speed_idx = POWERUP_SPAWN_SPEEDS.index(settings["powerup_spawn_speed"])
                        settings["powerup_spawn_speed"] = POWERUP_SPAWN_SPEEDS[
                            (speed_idx + step) % len(POWERUP_SPAWN_SPEEDS)]
                    elif 2 <= idx < 2 + len(POWERUP_TYPES):
                        ptype = POWERUP_TYPES[idx - 2]
                        enabled_count = sum(settings["enabled_powerups"].values())
                        if settings["enabled_powerups"][ptype] and enabled_count <= 1:
                            continue
                        settings["enabled_powerups"][ptype] = not settings["enabled_powerups"][ptype]
                        POWERUP_SPAWN_BAG = []


                    elif idx == len(menu_items) - 1:
                        return

        pygame.display.flip()
        clock.tick(FPS)


def menu():
    idx = 0
    colour_values = [colour for _, colour in COLOUR_OPTIONS]
    b_col_idx = colour_values.index(settings["blue_colour"]) if settings["blue_colour"] in colour_values else 0
    p_col_idx = colour_values.index(settings["pink_colour"]) if settings["pink_colour"] in colour_values else 1
    while True:
        draw_gradient(screen, (70, 200, 230), (245, 105, 175))
        draw_world_backdrop(screen, MAPS[settings["map_index"]])
        draw_panel(screen, pygame.Rect(WIDTH // 2 - 360, 42, 720, 635),
                   fill=(8, 16, 34, 150), border=(255, 255, 255, 95))
        title_rect = pygame.Rect(WIDTH // 2 - 340, 58, 680, 120)
        draw_text_fit(screen, "TAG GAME", MENU_TITLE_FONT, WHITE, title_rect)

        menu_items = [
            f"Game Time: {settings['game_time']}s",
            f"Double Jump: {'ON (Huge)' if is_huge_map(MAPS[settings['map_index']]) else ('ON' if settings['double_jump'] else 'OFF')}",
            f"Map: {MAPS[settings['map_index']]['name']}",
            f"P1: {COLOUR_OPTIONS[b_col_idx][0]}",
            f"P2: {COLOUR_OPTIONS[p_col_idx][0]}",
            f"Bots: {BOT_MODES[settings['bot_mode']]}",
            f"Bot Difficulty: {settings['bot_difficulty']}",
            f"Portals: {settings['portal_count']}",
            "POWERUPS",
            "START GAME"
        ]

        for i, item in enumerate(menu_items):
            y = 184 + i * 48
            selected = i == idx
            row_rect = pygame.Rect(WIDTH // 2 - 330, y - 9, 660, 42)
            if selected:
                draw_panel(screen, row_rect, fill=(255, 255, 255, 55), border=(255, 245, 120, 210))
                pygame.draw.circle(screen, YELLOW, (row_rect.left + 28, row_rect.centery), 8)
            else:
                pygame.draw.rect(screen, (0, 0, 0, 40), row_rect, border_radius=14)
            c = YELLOW if selected else WHITE
            draw_text_fit(screen, item, BIG_FONT, c, row_rect)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.VIDEORESIZE:
                resize_window(event.w, event.h)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:   idx = (idx - 1) % len(menu_items)
                if event.key == pygame.K_DOWN: idx = (idx + 1) % len(menu_items)
                if event.key in [pygame.K_LEFT, pygame.K_RIGHT]:
                    step = 1 if event.key == pygame.K_RIGHT else -1
                    if idx == 0: settings["game_time"] = max(10, settings["game_time"] + step * 10)
                    if idx == 1 and not is_huge_map(MAPS[settings["map_index"]]): settings["double_jump"] = not settings["double_jump"]
                    if idx == 2:
                        settings["map_index"] = (settings["map_index"] + step) % len(MAPS)
                        if is_huge_map(MAPS[settings["map_index"]]):
                            settings["double_jump"] = True
                    if idx == 3:
                        b_col_idx = (b_col_idx + step) % len(COLOUR_OPTIONS)
                        settings["blue_colour"], settings["blue_name"] = (
                            COLOUR_OPTIONS[b_col_idx][1], COLOUR_OPTIONS[b_col_idx][0])
                    if idx == 4:
                        p_col_idx = (p_col_idx + step) % len(COLOUR_OPTIONS)
                        settings["pink_colour"], settings["pink_name"] = (
                            COLOUR_OPTIONS[p_col_idx][1], COLOUR_OPTIONS[p_col_idx][0])
                    if idx == 5:
                        settings["bot_mode"] = (settings["bot_mode"] + step) % len(BOT_MODES)
                    if idx == 6:
                        diff_idx = BOT_DIFFICULTIES.index(settings["bot_difficulty"])
                        settings["bot_difficulty"] = BOT_DIFFICULTIES[(diff_idx + step) % len(BOT_DIFFICULTIES)]
                    if idx == 7:
                        portal_idx = PORTAL_COUNT_OPTIONS.index(settings["portal_count"])
                        settings["portal_count"] = PORTAL_COUNT_OPTIONS[(portal_idx + step) % len(PORTAL_COUNT_OPTIONS)]
                if event.key == pygame.K_RETURN and idx == 8:
                    powerup_settings_menu()
                if event.key == pygame.K_RETURN and idx == 9:
                    return

        pygame.display.flip()
        clock.tick(FPS)


def pause_menu():
    idx = 0
    menu_items = ["Global Volume", "SFX Volume", "Music Volume", "Resume", "Leave", "Quit Game"]

    while True:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))
        screen.blit(overlay, (0, 0))

        pygame.draw.rect(screen, (25, 25, 35),
                         (WIDTH // 2 - 330, 70, 660, 620), border_radius=18)
        pygame.draw.rect(screen, WHITE,
                         (WIDTH // 2 - 330, 70, 660, 620), width=4, border_radius=18)
        draw_text(screen, "PAUSED", TITLE_FONT, WHITE, WIDTH // 2, 145, True)

        rows = [
            ("Global Volume", settings["global_volume"]),
            ("SFX Volume",    settings["sfx_volume"]),
            ("Music Volume",  settings["music_volume"])
        ]

        for i, (label, value) in enumerate(rows):
            y        = 250 + i * 65
            selected = idx == i
            colour   = YELLOW if selected else WHITE
            draw_text(screen, f"{label}: {value}%", FONT, colour, WIDTH // 2 - 285, y)
            draw_volume_bar(screen, WIDTH // 2 - 60, y + 8, value, selected)

        draw_text(screen, "RESUME",    BIG_FONT, YELLOW if idx == 3 else WHITE, WIDTH // 2, 430, True)
        draw_text(screen, "LEAVE",     BIG_FONT, YELLOW if idx == 4 else WHITE, WIDTH // 2, 478, True)
        draw_text(screen, "QUIT GAME", BIG_FONT, YELLOW if idx == 5 else WHITE, WIDTH // 2, 526, True)
        draw_text(screen, "Esc: resume",           FONT, WHITE, WIDTH // 2, 590, True)
        draw_text(screen, "Enter: select",         FONT, WHITE, WIDTH // 2, 616, True)
        draw_text(screen, "Arrow keys: navigate",  FONT, WHITE, WIDTH // 2, 642, True)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.VIDEORESIZE:
                resize_window(event.w, event.h)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                if event.key == pygame.K_UP:
                    idx = (idx - 1) % len(menu_items)
                if event.key == pygame.K_DOWN:
                    idx = (idx + 1) % len(menu_items)
                if event.key in [pygame.K_LEFT, pygame.K_RIGHT] and idx <= 2:
                    step       = 5 if event.key == pygame.K_RIGHT else -5
                    volume_key = ["global_volume", "sfx_volume", "music_volume"][idx]
                    settings[volume_key] = max(0, min(100, settings[volume_key] + step))
                    apply_volume_settings()
                if event.key == pygame.K_RETURN:
                    if idx == 3: return
                    if idx == 4: return "menu"
                    if idx == 5: pygame.quit(); sys.exit()

        pygame.display.flip()
        clock.tick(FPS)


def game():
    global camera_x, camera_y, camera_zoom, WORLD_WIDTH, WORLD_HEIGHT
    cmap      = MAPS[settings["map_index"]]
    if is_huge_map(cmap):
        settings["double_jump"] = True
    WORLD_WIDTH = cmap.get("world_width", 3200)
    WORLD_HEIGHT = cmap.get("world_height", 1800)
    platforms = [Platform(*p) for p in cmap["platforms"]]
    bushes    = [bush_on_platform(random.choice(platforms)) for _ in range(6)]
    portal_pairs = make_portal_pairs(platforms)
    portals = [gate for pair in portal_pairs for gate in pair]

    blue_p = Player(400,  1500, settings["blue_colour"],
                    {"left": pygame.K_LEFT, "right": pygame.K_RIGHT, "jump": pygame.K_UP},
                    settings["blue_name"])
    pink_p = Player(WORLD_WIDTH - 400, 1500, settings["pink_colour"],
                    {"left": pygame.K_a, "right": pygame.K_d, "jump": pygame.K_w},
                    settings["pink_name"])

    blue_p.is_it, pink_p.is_it = random.choice([(True, False), (False, True)])
    timer         = settings["game_time"] * FPS
    winner_text   = ""
    reset_bot_memories()

    # ---- powerup state ----
    powerups          = []
    powerup_spawn_t   = powerup_spawn_frames()   # countdown to next spawn
    # Pre-spawn a couple of powerups so the map isn't empty at the start
    if settings["powerups_enabled"]:
        for _ in range(2):
            powerup = spawn_powerup(platforms)
            if powerup:
                powerups.append(powerup)

    while True:
        # =====================================================
        # 1. LOGIC
        # =====================================================
        if timer > 0:
            timer -= 1
            keys = pygame.key.get_pressed()
            bot_speed = BOT_SETTINGS[settings["bot_difficulty"]]["speed"]
            blue_p.bot_speed_mult = bot_speed if player_is_bot(1) else 1.0
            pink_p.bot_speed_mult = bot_speed if player_is_bot(2) else 1.0
            bot_keys._powerups = powerups
            blue_keys = bot_keys(blue_p, pink_p, platforms) if player_is_bot(1) else keys
            pink_keys = bot_keys(pink_p, blue_p, platforms) if player_is_bot(2) else keys

            # Bot ability usage — trigger when it makes tactical sense, scaled by difficulty
            ability_thresholds = {
                "Easy":       {"freeze": 100, "magnet_chase": 150, "magnet_flee": 80,  "clone": 180, "slam_dist": 140},
                "Normal":     {"freeze": 150, "magnet_chase": 190, "magnet_flee": 110, "clone": 260, "slam_dist": 180},
                "Challenge":  {"freeze": 190, "magnet_chase": 230, "magnet_flee": 130, "clone": 320, "slam_dist": 210},
                "Hard":       {"freeze": 220, "magnet_chase": 270, "magnet_flee": 150, "clone": 380, "slam_dist": 240},
                "Impossible": {"freeze": 260, "magnet_chase": 320, "magnet_flee": 180, "clone": 450, "slam_dist": 280},
            }
            thr = ability_thresholds[settings["bot_difficulty"]]
            for bot_p, opp_p in [(blue_p, pink_p), (pink_p, blue_p)]:
                if not player_is_bot(1 if bot_p is blue_p else 2):
                    continue
                dist = abs(bot_p.rect.centerx - opp_p.rect.centerx)
                # Freeze: it-bot uses when close to tag; not-it bot uses when being caught
                if bot_p.freezetag_ready:
                    if bot_p.is_it and dist < thr["freeze"]:
                        activate_freeze(bot_p, opp_p)
                    elif not bot_p.is_it and dist < thr["freeze"] * 0.6:
                        activate_freeze(bot_p, opp_p)
                # Magnet: pull when chasing, repulse when fleeing
                if bot_p.magnet_repulse_ready:
                    if bot_p.is_it and dist < thr["magnet_chase"]:
                        activate_magnet_repulse(bot_p, opp_p)
                    elif not bot_p.is_it and dist < thr["magnet_flee"]:
                        activate_magnet_repulse(bot_p, opp_p)
                # Clone: deploy when fleeing and opponent closing in
                if bot_p.clone_timer > 0 and not bot_p.spawned_clones and not bot_p.is_it and dist < thr["clone"]:
                    activate_clone_decoy(bot_p, platforms)
                # Ground slam: use when airborne and roughly above opponent
                if (bot_p.ground_slam_timer > 0 and not bot_p.is_it
                        and not bot_p.on_ground and dist < thr["slam_dist"]
                        and bot_p.rect.centery < opp_p.rect.centery - 40):
                    activate_ground_slam(bot_p)
            blue_p.update(platforms, blue_keys)
            pink_p.update(platforms, pink_keys)

            # --- tagging (shield blocks) ---
            if (blue_p.rect.colliderect(pink_p.rect)
                    and blue_p.tag_cooldown == 0
                    and pink_p.tag_cooldown == 0):
                tagger = blue_p if blue_p.is_it else pink_p
                target = pink_p if blue_p.is_it else blue_p
                if not target.has("shield"):
                    # Notify bot memories before the swap
                    if player_is_bot(1 if target is blue_p else 2):
                        get_bot_memory(target).record_tag_event(target, got_tagged=True)
                    if player_is_bot(1 if tagger is blue_p else 2):
                        get_bot_memory(tagger).record_tag_event(tagger, got_tagged=False)
                    blue_p.is_it, pink_p.is_it = not blue_p.is_it, not pink_p.is_it
                    blue_p.tag_cooldown = pink_p.tag_cooldown = TAG_COOLDOWN

            # --- portals ---
            for p in [blue_p, pink_p]:
                in_portal = False
                for gate_a, gate_b in portal_pairs:
                    if p.rect.colliderect(gate_a.rect):
                        in_portal = True
                        if p.last_portal != gate_a:
                            p.rect.center, p.last_portal = gate_b.rect.center, gate_b
                        break
                    if p.rect.colliderect(gate_b.rect):
                        in_portal = True
                        if p.last_portal != gate_b:
                            p.rect.center, p.last_portal = gate_a.rect.center, gate_a
                        break
                if not in_portal:
                    p.last_portal = None
            # --- bush hiding ---
            blue_p.hidden = any(blue_p.rect.colliderect(b.rect) for b in bushes)
            pink_p.hidden = any(pink_p.rect.colliderect(b.rect) for b in bushes)
            update_clones(blue_p, pink_p)
            update_clones(pink_p, blue_p)
            apply_ground_slam_hits(blue_p, pink_p)
            apply_ground_slam_hits(pink_p, blue_p)

            if settings["powerups_enabled"]:
                # --- powerup spawning ---
                powerup_spawn_t -= 1
                if powerup_spawn_t <= 0:
                    if len(powerups) < MAX_ACTIVE_POWERUPS:
                        powerup = spawn_powerup(platforms)
                        if powerup:
                            powerups.append(powerup)
                    powerup_spawn_t = powerup_spawn_frames()

                # --- powerup update + collection ---
                for pu in powerups:
                    pu.update()

                for pu in list(powerups):
                    if pu.collected:
                        powerups.remove(pu)
                        continue
                    for player in [blue_p, pink_p]:
                        if player.rect.colliderect(pu.rect):
                            # Shield cannot be picked up by "it"
                            if pu.ptype in ("shield", "ground_slam") and player.is_it:
                                continue
                            pu.collected = True
                            if pu.ptype == "teleport":
                                # Land on a random low-ish platform
                                eligible = [p for p in platforms[1:] if p.rect.y >= 700]
                                if not eligible:
                                    eligible = platforms[1:]
                                dest  = random.choice(eligible)
                                pad   = 20
                                tx    = random.randint(
                                    dest.rect.left  + pad,
                                    max(dest.rect.left + pad,
                                        dest.rect.right - pad - PLAYER_SIZE))
                                ty    = dest.rect.top - PLAYER_SIZE
                                player.rect.x = tx
                                player.rect.y = ty
                                player.vel_x  = 0
                                player.vel_y  = 0
                            elif pu.ptype == "swap_places":
                                swap_player_positions(blue_p, pink_p)
                            elif pu.ptype == "freeze_tag":
                                player.freezetag_ready = True
                            elif pu.ptype == "magnet_repulse":
                                player.magnet_repulse_ready = True
                            elif pu.ptype == "clone_decoy":
                                player.clone_timer = POWERUP_DURATION["clone_decoy"]
                            elif pu.ptype == "ground_slam":
                                player.ground_slam_timer = POWERUP_DURATION["ground_slam"]
                            else:
                                player.apply_powerup(pu.ptype)
                            break   # one player per powerup

            # --- camera ---
            pad = 190
            left = min(blue_p.rect.left, pink_p.rect.left) - pad
            right = max(blue_p.rect.right, pink_p.rect.right) + pad
            top = min(blue_p.rect.top, pink_p.rect.top) - pad
            bottom = max(blue_p.rect.bottom, pink_p.rect.bottom) + pad
            cx = (left + right) / 2
            cy = (top + bottom) / 2
            target_zoom = max(0.25, min(WIDTH / max(1, right - left), HEIGHT / max(1, bottom - top), 1.0))
            if target_zoom < camera_zoom:
                camera_zoom = target_zoom
            else:
                camera_zoom += (target_zoom - camera_zoom) * 0.08

            target_x = cx - WIDTH / (2 * camera_zoom)
            target_y = cy - HEIGHT / (2 * camera_zoom)
            camera_x += (target_x - camera_x) * 0.1
            camera_y += (target_y - camera_y) * 0.1

            view_w = WIDTH / camera_zoom
            view_h = HEIGHT / camera_zoom
            if camera_x > left:
                camera_x = left
            if camera_x + view_w < right:
                camera_x = right - view_w
            if camera_y > top:
                camera_y = top
            if camera_y + view_h < bottom:
                camera_y = bottom - view_h
            camera_x = max(0, min(camera_x, max(0, WORLD_WIDTH - view_w)))
            camera_y = max(0, min(camera_y, max(0, WORLD_HEIGHT - view_h)))

        else:
            if not winner_text:
                winner_text = (f"{pink_p.name} WINS!" if blue_p.is_it
                               else f"{blue_p.name} WINS!")

        # =====================================================
        # 2. DRAW
        # =====================================================
        draw_gradient(screen, cmap["background_top"], cmap["background_bottom"])
        draw_world_backdrop(screen, cmap)

        # World objects
        for obj in platforms + bushes + portals:
            obj.draw(screen)

        # Powerup pickups
        for pu in powerups:
            pu.draw(screen)

        # Players — invisible players show only as a ghost silhouette
        for clone in blue_p.spawned_clones + pink_p.spawned_clones:
            clone.draw(screen)

        for player in [blue_p, pink_p]:
            if player.hidden or player.has("invisibility"):
                player.draw_ghost(screen)
            else:
                player.draw(screen)

        # --- HUD ---
        draw_text(screen, f"TIME: {max(0, timer // FPS)}", BIG_FONT, WHITE, 30, 20)

        # Active powerup bars  (P1 top-left, P2 top-right)
        draw_powerup_hud(screen, blue_p, 30,         65, align_right=False)
        draw_powerup_hud(screen, pink_p, WIDTH - 30, 65, align_right=True)

        # --- legend strip (first 3 s only so it doesn't clutter) ---
        if settings["powerups_enabled"] and timer > settings["game_time"] * FPS - 3 * FPS:
            _draw_powerup_legend(screen)

        # --- game-over overlay ---
        if timer <= 0:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            draw_text(screen, "GAME OVER",              TITLE_FONT, WHITE,  WIDTH // 2, HEIGHT // 2 - 100, True)
            draw_text(screen, winner_text,              TITLE_FONT, YELLOW, WIDTH // 2, HEIGHT // 2,       True)
            draw_text(screen, "PRESS ENTER TO RESTART", FONT,       WHITE,  WIDTH // 2, HEIGHT // 2 + 150, True)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.VIDEORESIZE:
                resize_window(event.w, event.h)
            if event.type == pygame.KEYDOWN and timer > 0:
                if event.key == ability_key_for_player(1):
                    activate_player_ability(blue_p, pink_p, platforms)
                if event.key == ability_key_for_player(2):
                    activate_player_ability(pink_p, blue_p, platforms)
            if event.type == pygame.KEYDOWN and timer > 0 and event.key == pygame.K_ESCAPE:
                if pause_menu() == "menu":
                    return
            if event.type == pygame.KEYDOWN and timer <= 0 and event.key == pygame.K_RETURN:
                return

        pygame.display.flip()
        clock.tick(FPS)


# =========================================================
# POWERUP LEGEND  (shown briefly at game start)
# =========================================================
_LEGEND_ROWS = [
    ("speed",        "SPEED       x2 movement  –  10s"),
    ("jump_boost",   "JUMP        boosted jump height – 10s"),
    ("invisibility", "INVISIBILITY  vanish anywhere – 7s"),
    ("shield",       "SHIELD      block tags (not-it only) - 5s"),
    ("teleport",     "TELEPORT    instant random warp"),
    ("freeze_tag",   "FREEZE      one-use freeze"),
    ("clone_decoy",  "CLONE       decoy spawner - 15s"),
    ("magnet_repulse", "MAGNET    pull or repulse once"),
    ("swap_places",  "SWAP        trade places instantly"),
    ("ground_slam",  "SLAM        not-it ground slam - 15s"),
]

def _draw_powerup_legend(surface):
    rows = [row for row in _LEGEND_ROWS if settings["enabled_powerups"].get(row[0], False)]
    if not rows:
        return

    columns = 2 if len(rows) > 5 else 1
    rows_per_col = math.ceil(len(rows) / columns)
    box_w, box_h = 380 * columns, 35 + rows_per_col * 28
    pad_x, pad_y = max(20, (WIDTH - box_w) // 2), HEIGHT - box_h - 10
    bg = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    bg.fill((0, 0, 0, 145))
    surface.blit(bg, (pad_x, pad_y))
    pygame.draw.rect(surface, WHITE, (pad_x, pad_y, box_w, box_h), 1, border_radius=6)

    title = TINY_FONT.render("POWERUPS", True, YELLOW)
    surface.blit(title, (pad_x + (box_w - title.get_width()) // 2, pad_y + 6))

    for i, (ptype, desc) in enumerate(rows):
        col_x = pad_x + (i // rows_per_col) * 380
        row_i = i % rows_per_col
        col  = POWERUP_COLOURS[ptype]
        cy_i = pad_y + 30 + row_i * 28
        # Colour dot
        pygame.draw.circle(surface, col, (col_x + 16, cy_i + 8), 7)
        txt = TINY_FONT.render(desc, True, WHITE)
        surface.blit(txt, (col_x + 28, cy_i))


# =========================================================
# MAIN
# =========================================================
while True:
    menu()
    game()