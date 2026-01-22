# src/infrastructure/color_blenders/average_color_blender.py
"""Реализация смешивания цветов по среднему значению.
"""
from src.core.interfaces.color_blender import IColorBlender
from src.core.models.color import Color


class AverageColorBlender(IColorBlender):
    """Смешивание цветов по среднему значению.

    Формула из статьи: (c + c_i) / 2
    """

    def blend(self, color1: Color, color2: Color) -> Color:
        """Смешать два цвета.

        Args:
            color1: первый цвет
            color2: второй цвет

        Returns:
            Color: смешанный цвет

        """
        r = (color1.r + color2.r) / 2.0
        g = (color1.g + color2.g) / 2.0
        b = (color1.b + color2.b) / 2.0

        return Color(r, g, b)
