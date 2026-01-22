# src/infrastructure/transformations/swirl.py
"""Swirl трансформация (Variation 3).
"""
import math

from src.core.factories.point_factory import PointFactory
from src.core.interfaces.transformation import ITransformation
from src.core.models.point import Point


class Swirl(ITransformation):
    """Спиральная трансформация."""

    @property
    def name(self) -> str:
        """Отдаем имя трансформации."""
        return "swirl"

    def transform(self, point: Point) -> Point:
        """Трансформируем."""
        r = point.norm

        # Используем остаток от деления на 2π для избежания переполнения
        r2 = r * r
        r2_mod = r2 % (2 * math.pi)  # sin/cos периодичны с периодом 2π

        sin_r2 = math.sin(r2_mod)
        cos_r2 = math.cos(r2_mod)

        x = point.x * sin_r2 - point.y * cos_r2
        y = point.x * cos_r2 + point.y * sin_r2

        return PointFactory.create(x, y)
