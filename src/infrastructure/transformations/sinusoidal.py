# src/infrastructure/transformations/sinusoidal.py
"""Sinusoidal трансформация (Variation 1).
"""
import math

from src.core.factories.point_factory import PointFactory
from src.core.interfaces.transformation import ITransformation
from src.core.models.point import Point


class Sinusoidal(ITransformation):
    """Синусоидальная трансформация."""

    @property
    def name(self) -> str:
        """Отдаем имя трансформации."""
        return "sinusoidal"

    def transform(self, point: Point) -> Point:
        """Применить синусоидальное преобразование."""
        x = math.sin(point.x)
        y = math.sin(point.y)
        return PointFactory.create(x, y)
