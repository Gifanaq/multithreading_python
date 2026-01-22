# src/core/interfaces/color_blender.py
"""Абстрактный класс для смешивания цветов.
"""
from abc import ABC, abstractmethod

from src.core.models.color import Color


class IColorBlender(ABC):
    """Абстрактный базовый класс для смешивания цветов."""

    @abstractmethod
    def blend(self, color1: Color, color2: Color) -> Color:
        """Смешать два цвета.

        Args:
            color1: первый цвет
            color2: второй цвет

        Returns:
            Color: смешанный цвет

        """
