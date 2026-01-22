# src/infrastructure/image_processors/log_density_processor.py
"""Обработчик логарифмической плотности.
"""
import math

from src.core.interfaces.image_processor import IImageProcessor
from src.core.models.pixel import Pixel
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


class LogDensityProcessor(IImageProcessor):
    """Применяет логарифмическое преобразование плотности."""

    def __init__(self, epsilon: float = 1e-10) -> None:
        """Инициализировать обработчик.

        Args:
            epsilon: маленькое значение для избежания log(0)

        """
        self.epsilon = epsilon

    def process(self, pixels: list[list[Pixel]]) -> list[list[Pixel]]:
        """Применить логарифмическое преобразование плотности.

        Args:
            pixels: матрица пикселей

        Returns:
            List[List[Pixel]]: преобразованная матрица

        """
        height = len(pixels)
        if height == 0:
            return pixels

        width = len(pixels[0])
        result = [[Pixel() for _ in range(width)] for _ in range(height)]

        for y in range(height):
            for x in range(width):
                pixel = pixels[y][x]

                # Пропускаем пиксели без данных
                if pixel.alpha <= 0:
                    continue

                # Логарифмическое преобразование плотности
                # log(density + epsilon) для избежания log(0)
                log_factor = math.log(pixel.alpha + self.epsilon)

                # Масштабируем цветовые каналы
                # Если pixel.alpha = 0, scale = 0 (уже обработано выше)
                scale = log_factor / pixel.alpha

                result[y][x] = Pixel(
                    r=pixel.r * scale,
                    g=pixel.g * scale,
                    b=pixel.b * scale,
                    alpha=pixel.alpha,
                )

        return result
