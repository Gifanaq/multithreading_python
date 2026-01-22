# src/infrastructure/image_processors/gamma_processor.py
"""Обработчик гамма-коррекции.
"""
import math

from src.core.exceptions import InvalidGammaError, InvalidVibrancyError
from src.core.interfaces.image_processor import IImageProcessor
from src.core.models.pixel import Pixel


class GammaProcessor(IImageProcessor):
    """Применяет гамма-коррекцию с поддержкой vibrancy."""

    def __init__(self, gamma: float, vibrancy: float = 0.0) -> None:
        """Инициализировать обработчик.

        Args:
            gamma: значение гаммы (> 0)
            vibrancy: значение насыщенности (0.0-1.0)

        Raises:
            InvalidGammaError: если гамма некорректна
            InvalidVibrancyError: если vibrancy некорректна

        """
        if gamma <= 0:
            raise InvalidGammaError(f"Гамма должна быть > 0, получена {gamma}")

        if not 0.0 <= vibrancy <= 1.0:
            raise InvalidVibrancyError(
                f"Vibrancy должна быть в диапазоне [0, 1], получена {vibrancy}"
            )

        self.gamma = gamma
        self.vibrancy = vibrancy
        self.gamma_inv = 1.0 / gamma

    def process(self, pixels: list[list[Pixel]]) -> list[list[Pixel]]:
        """Применить гамма-коррекцию.

        Args:
            pixels: матрица пикселей

        Returns:
            List[List[Pixel]]: скорректированная матрица

        """
        height = len(pixels)
        if height == 0:
            return pixels

        width = len(pixels[0])

        # Быстрая проверка крайних случаев
        if self.vibrancy >= 1.0:
            return self._apply_gamma_via_alpha(pixels, height, width)
        if self.vibrancy <= 0.0:
            return self._apply_gamma_direct(pixels, height, width)
        # Интерполяция между двумя методами
        return self._apply_gamma_interpolated(pixels, height, width)

    def _apply_gamma_via_alpha(
        self, pixels: list[list[Pixel]], height: int, width: int
    ) -> list[list[Pixel]]:
        """Применить гамма через альфа-канал (vibrancy >= 1.0)."""
        result = [[Pixel() for _ in range(width)] for _ in range(height)]

        for y in range(height):
            for x in range(width):
                pixel = pixels[y][x]
                if pixel.alpha <= 0:
                    continue

                # Применяем гамма к альфа-каналу, затем масштабируем цвета
                alpha_gamma = math.pow(pixel.alpha, self.gamma_inv)
                scale = alpha_gamma / pixel.alpha

                result[y][x] = Pixel(
                    r=pixel.r * scale,
                    g=pixel.g * scale,
                    b=pixel.b * scale,
                    alpha=pixel.alpha,
                )

        return result

    def _apply_gamma_direct(
        self, pixels: list[list[Pixel]], height: int, width: int
    ) -> list[list[Pixel]]:
        """Применить гамма к каждому каналу напрямую (vibrancy <= 0.0)."""
        result = [[Pixel() for _ in range(width)] for _ in range(height)]

        for y in range(height):
            for x in range(width):
                pixel = pixels[y][x]

                result[y][x] = Pixel(
                    r=math.pow(pixel.r, self.gamma_inv) if pixel.r > 0 else 0,
                    g=math.pow(pixel.g, self.gamma_inv) if pixel.g > 0 else 0,
                    b=math.pow(pixel.b, self.gamma_inv) if pixel.b > 0 else 0,
                    alpha=pixel.alpha,
                )

        return result

    def _apply_gamma_interpolated(
        self, pixels: list[list[Pixel]], height: int, width: int
    ) -> list[list[Pixel]]:
        """Интерполировать между двумя методами (0.0 < vibrancy < 1.0)."""
        # Применяем оба метода
        pixels_via_alpha = self._apply_gamma_via_alpha(pixels, height, width)
        pixels_direct = self._apply_gamma_direct(pixels, height, width)

        result = [[Pixel() for _ in range(width)] for _ in range(height)]
        v = self.vibrancy  # vibrancy

        for y in range(height):
            for x in range(width):
                p1 = pixels_via_alpha[y][x]
                p2 = pixels_direct[y][x]
                original = pixels[y][x]

                result[y][x] = Pixel(
                    r=p1.r * v + p2.r * (1 - v),
                    g=p1.g * v + p2.g * (1 - v),
                    b=p1.b * v + p2.b * (1 - v),
                    alpha=original.alpha,
                )

        return result
