# src/core/interfaces/transform_selector.py
"""Абстрактный класс для выбора трансформаций.
"""
from abc import ABC, abstractmethod


class ITransformSelector(ABC):
    """Абстрактный базовый класс для выбора трансформаций."""

    @abstractmethod
    def select(self) -> int:
        """Выбрать индекс трансформации.

        Returns:
            int: индекс выбранной трансформации

        """

    @abstractmethod
    def get_weights(self) -> list[float]:
        """Получить веса трансформаций.

        Returns:
            List[float]: список весов

        """
