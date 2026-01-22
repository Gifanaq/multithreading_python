# src/core/interfaces/affine_transformer.py
"""Абстрактный класс аффинного преобразователя.
"""
from abc import ABC, abstractmethod

from src.core.models.point import Point


class IAffineTransformer(ABC):
    """Абстрактный базовый класс для аффинных преобразователей."""

    @abstractmethod
    def transform(self, point: Point) -> Point:
        """Применить аффинное преобразование к точке.

        Args:
            point: исходная точка

        Returns:
            Point: преобразованная точка

        """
