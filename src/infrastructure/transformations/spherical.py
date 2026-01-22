# src/infrastructure/transformations/spherical.py
"""Spherical трансформация (Variation 2).
"""


from src.core.factories.point_factory import PointFactory
from src.core.interfaces.transformation import ITransformation
from src.core.models.point import Point


class Spherical(ITransformation):
    """Сферическая трансформация."""

    @property
    def name(self) -> str:
        """Отдаем имя трансформации."""
        return "spherical"

    def transform(self, point: Point) -> Point:
        """Применить сферическое преобразование."""
        r = point.norm
        if r == 0:
            return PointFactory.create(0, 0)

        factor = 1.0 / (r * r)
        x = point.x * factor
        y = point.y * factor
        return PointFactory.create(x, y)
