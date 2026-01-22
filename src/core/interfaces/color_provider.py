# src/core/interfaces/color_provider.py
"""Абстрактный класс провайдера цветов.
"""
from abc import ABC, abstractmethod

from src.core.models.color import Color


class IColorProvider(ABC):
    """Абстрактный базовый класс для провайдеров цветов."""

    @abstractmethod
    def get_color(self, transform_index: int) -> Color:
        """Получить цвет для трансформации с указанным индексом.

        Args:
            transform_index: индекс трансформации

        Returns:
            Color: цвет для этой трансформации

        """
