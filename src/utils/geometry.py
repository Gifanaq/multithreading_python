# src/utils/geometry.py
"""Утилиты для геометрических преобразований."""
import math

from src.core.factories.point_factory import PointFactory
from src.core.models.point import Point


def to_polar(point: Point) -> tuple[float, float]:
    """Преобразовать точку в полярные координаты.

    Args:
        point: декартова точка

    Returns:
        Tuple[float, float]: (радиус, угол)

    """
    r = point.norm
    theta = point.angle
    return r, theta


def from_polar(r: float, theta: float) -> Point:
    """Создать точку из полярных координат.

    Args:
        r: радиус
        theta: угол в радианах

    Returns:
        Point: декартова точка

    """
    x = r * math.cos(theta)
    y = r * math.sin(theta)
    return PointFactory.create(x, y)


def normalize_coordinates(
    point: Point, old_min: float, old_max: float, new_min: float, new_max: float
) -> Point:
    """Нормализовать координаты точки.

    Args:
        point: исходная точка
        old_min: старый минимум
        old_max: старый максимум
        new_min: новый минимум
        new_max: новый максимум

    Returns:
        Point: нормализованная точка

    """
    x_normalized = (point.x - old_min) / (old_max - old_min) * (
        new_max - new_min
    ) + new_min
    y_normalized = (point.y - old_min) / (old_max - old_min) * (
        new_max - new_min
    ) + new_min
    return PointFactory.create(x_normalized, y_normalized)


def clamp_point(point: Point, min_val: float, max_val: float) -> Point:
    """Ограничить координаты точки.

    Args:
        point: исходная точка
        min_val: минимальное значение
        max_val: максимальное значение

    Returns:
        Point: ограниченная точка

    """
    x = max(min_val, min(point.x, max_val))
    y = max(min_val, min(point.y, max_val))
    return PointFactory.create(x, y)
