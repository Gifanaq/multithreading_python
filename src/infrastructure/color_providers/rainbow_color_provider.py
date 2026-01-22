# src/infrastructure/color_providers/rainbow_color_provider.py
"""Провайдер цветов радуги.
"""
import colorsys

from src.core.factories.color_factory import ColorFactory
from src.core.interfaces.color_provider import IColorProvider
from src.core.models.color import Color


class RainbowColorProvider(IColorProvider):
    """Провайдер цветов радуги.

    Создает цвета по спектру радуги.
    """

    def __init__(self) -> None:
        """Инициализировать провайдер."""
        self._colors_cache: dict[int, Color] = {}

    def get_color(self, transform_index: int) -> Color:
        """Получить цвет для трансформации.

        Args:
            transform_index: индекс трансформации

        Returns:
            Color: цвет радуги

        """
        if transform_index not in self._colors_cache:
            # Распределяем цвета по радуге
            hue = (transform_index * 0.1) % 1.0  # 0.1 шаг по hue
            saturation = 0.9  # Высокая насыщенность
            value = 0.9  # Высокая яркость

            r, g, b = colorsys.hsv_to_rgb(hue, saturation, value)
            color = ColorFactory.create(r, g, b)
            self._colors_cache[transform_index] = color

        return self._colors_cache[transform_index]
