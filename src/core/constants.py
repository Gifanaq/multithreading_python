# src/core/constants.py
"""Константы домена."""

# Размеры
DEFAULT_WIDTH = 1920
DEFAULT_HEIGHT = 1080
MAX_WIDTH = 10000
MAX_HEIGHT = 10000

# Итерации
DEFAULT_ITERATIONS = 2500
BURN_IN_ITERATIONS = 20
MAX_ITERATIONS = 10_000_000

# Биединичный квадрат
BIUNIT_MIN = -1.0
BIUNIT_MAX = 1.0

# Гамма
DEFAULT_GAMMA = 2.2
MIN_GAMMA = 0.1
MAX_GAMMA = 10.0

# Потоки
DEFAULT_THREADS = 1
MAX_THREADS = 32

# Трансформации (имена из статьи)
BASE_TRANSFORMATIONS = [
    "linear",
    "sinusoidal",
    "spherical",
    "swirl",
    "horseshoe",
    "polar",
    "handkerchief",
    "heart",
    "disc",
    "spiral",
]
