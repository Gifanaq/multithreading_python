# src/core/factories/point_factory.py
"""Фабрика точек."""
import random

from src.core.models.point import Point
from src.core.validators.point_validator import PointValidator


class PointFactory:
    """Фабрика для создания валидных точек."""

    @staticmethod
    def create(x:  float, y:  float) -> Point:
        """Создать точку с валидацией.

        Args:
            x: координата X
            y: координата Y

        Returns:
            Point: валидная точка

        Raises:
            InvalidPointError: если координаты некорректны

        """
        point = Point(float(x), float(y))
        PointValidator.validate(point)
        return point

    @staticmethod
    def create_random(
        rng: random.Random, min_val: float = -1.0, max_val: float = 1.0
    ) -> Point:
        """Создать случайную точку в заданном диапазоне.

        Args:
            rng: генератор случайных чисел
            min_val: минимальное значение координат
            max_val: максимальное значение координат

        Returns:
            Point: случайная точка

        """
        return PointFactory.create(
            rng.uniform(min_val, max_val), rng.uniform(min_val, max_val)
        )

    @staticmethod
    def create_origin() -> Point:
        """Создать точку в начале координат."""
        return PointFactory.create(0.0, 0.0)
