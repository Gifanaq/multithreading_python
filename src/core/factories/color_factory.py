# src/core/factories/color_factory.py
"""Фабрика цветов."""
import random

from src.core.models.color import Color
from src.core.validators.color_validator import ColorValidator


class ColorFactory:
    """Фабрика для создания валидных цветов."""

    @staticmethod
    def create(
        r:  float, g:  float, b:  float
    ) -> Color:
        """Создать цвет с валидацией.

        Args:
            r: красный канал (0.0-1.0 или 0-255)
            g: зелёный канал (0.0-1.0 или 0-255)
            b: синий канал (0.0-1.0 или 0-255)

        Returns:
            Color: валидный цвет

        Raises:
            InvalidColorError: если значения некорректны

        """
        # Если переданы значения 0-255, нормализуем
        if isinstance(r, int) and 0 <= r <= 255:
            r = r / 255.0
        if isinstance(g, int) and 0 <= g <= 255:
            g = g / 255.0
        if isinstance(b, int) and 0 <= b <= 255:
            b = b / 255.0

        color = Color(float(r), float(g), float(b))
        ColorValidator.validate(color)
        return color

    @staticmethod
    def create_random(rng: random.Random) -> Color:
        """Создать случайный цвет.

        Args:
            rng: генератор случайных чисел

        Returns:
            Color: случайный цвет

        """
        return ColorFactory.create(rng.random(), rng.random(), rng.random())

    @staticmethod
    def create_white() -> Color:
        """Создать белый цвет."""
        return ColorFactory.create(1.0, 1.0, 1.0)

    @staticmethod
    def create_black() -> Color:
        """Создать чёрный цвет."""
        return ColorFactory.create(0.0, 0.0, 0.0)

    @staticmethod
    def create_gray(intensity: float = 0.5) -> Color:
        """Создать серый цвет.

        Args:
            intensity: интенсивность (0.0-1.0)

        Returns:
            Color: серый цвет

        """
        return ColorFactory.create(intensity, intensity, intensity)
