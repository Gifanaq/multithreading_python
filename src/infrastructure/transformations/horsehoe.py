# src/infrastructure/transformations/horseshoe.py
"""Horseshoe трансформация (Variation 4).
"""
import math

from src.core.factories.point_factory import PointFactory
from src.core.interfaces.transformation import ITransformation
from src.core.models.point import Point


class Horseshoe(ITransformation):
    """Трансформация "подкова"."""

    @property
    def name(self) -> str:
        """Отдаем имя трансформации."""
        return "horseshoe"

    def transform(self, point: Point) -> Point:
        """Производим трансформацию."""
        r = point.norm

        # Добавляем защиту от деления на ноль и очень маленьких значений
        EPSILON = 1e-10
        if r < EPSILON:
            return PointFactory.create(0, 0)

        x = point.x
        y = point.y

        # Безопасное деление
        inv_r = 1.0 / r

        new_x = (x - y) * (x + y) * inv_r
        new_y = 2 * x * y * inv_r

        # Проверка на бесконечность/nan
        if not (math.isfinite(new_x) and math.isfinite(new_y)):
            return PointFactory.create(0, 0)

        return PointFactory.create(new_x, new_y)
