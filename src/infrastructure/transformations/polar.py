# src/infrastructure/transformations/polar.py
"""Polar трансформация (Variation 5).
"""
import math

from src.core.factories.point_factory import PointFactory
from src.core.interfaces.transformation import ITransformation
from src.core.models.point import Point


class Polar(ITransformation):
    """Полярная трансформация."""

    @property
    def name(self) -> str:
        """Отдаем имя трансформации."""
        return "polar"

    def transform(self, point: Point) -> Point:
        """Применить полярное преобразование.

        Формула: (theta/pi, r-1)
        """
        r = point.norm
        theta = point.angle  # Уже вычисляется как math.atan2(y, x)

        new_x = theta / math.pi
        new_y = r - 1

        return PointFactory.create(new_x, new_y)
