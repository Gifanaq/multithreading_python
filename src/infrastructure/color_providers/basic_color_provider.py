# src/infrastructure/color_providers/basic_color_provider.py
"""Базовый провайдер цветов.
"""
import colorsys
import random

from src.core.factories.color_factory import ColorFactory
from src.core.interfaces.color_provider import IColorProvider
from src.core.models.color import Color


class BasicColorProvider(IColorProvider):
    """Базовый провайдер цветов.

    Генерирует цвета на основе индекса трансформации.
    """

    def __init__(self, seed: float = 5.0) -> None:
        """Инициализировать провайдер.

        Args:
            seed: seed для генератора случайных чисел

        """
        self.rng = random.Random(seed)
        self._colors_cache: dict[int, Color] = {}

    def get_color(self, transform_index: int) -> Color:
        """Получить цвет для трансформации с указанным индексом.

        Args:
            transform_index: индекс трансформации

        Returns:
            Color: цвет для этой трансформации

        """
        # Используем кэш для одних и тех же индексов
        if transform_index not in self._colors_cache:
            color = self._generate_color(transform_index)
            self._colors_cache[transform_index] = color

        return self._colors_cache[transform_index]

    def _generate_color(self, transform_index: int) -> Color:
        """Сгенерировать цвет на основе индекса.

        Args:
            transform_index: индекс трансформации

        Returns:
            Color: сгенерированный цвет

        """
        # Используем золотое сечение для распределения оттенков
        golden_ratio = 0.618033988749895

        # Базовая hue основана на индексе
        hue = (transform_index * golden_ratio) % 1.0

        # Добавляем небольшую случайность для насыщенности и яркости
        saturation = 0.6 + self.rng.random() * 0.3  # 0.6-0.9
        value = 0.5 + self.rng.random() * 0.4  # 0.5-0.9

        # Преобразуем HSV в RGB
        r, g, b = colorsys.hsv_to_rgb(hue, saturation, value)

        return ColorFactory.create(r, g, b)

    def get_predefined_palette(self, num_colors: int) -> dict[int, Color]:
        """Получить предопределённую палитру цветов.

        Args:
            num_colors: количество цветов

        Returns:
            Dict[int, Color]: словарь цветов по индексам

        """
        palette = {}
        for i in range(num_colors):
            hue = i / max(num_colors, 1)
            saturation = 0.8
            value = 0.9

            r, g, b = colorsys.hsv_to_rgb(hue, saturation, value)
            palette[i] = ColorFactory.create(r, g, b)

        return palette

    def clear_cache(self) -> None:
        """Очистить кэш цветов."""
        self._colors_cache.clear()
