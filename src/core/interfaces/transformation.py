# src/core/interfaces/transformation.py
"""Абстрактный класс трансформации (вариации).
"""
from abc import ABC, abstractmethod
from typing import final

from src.core.models.point import Point


class ITransformation(ABC):
    """Абстрактный базовый класс для всех трансформаций."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Имя трансформации.

        Returns:
            str: уникальное имя трансформации

        """

    @abstractmethod
    def transform(self, point: Point) -> Point:
        """Преобразовать точку.

        Args:
            point: исходная точка

        Returns:
            Point: преобразованная точка

        """

    @final
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}')"

    @final
    def __str__(self) -> str:
        return self.name
