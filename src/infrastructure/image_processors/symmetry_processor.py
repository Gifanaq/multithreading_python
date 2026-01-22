# src/infrastructure/image_processors/symmetry_processor.py
"""Обработчик симметрии.
"""
import math

from src.core.exceptions import InvalidSymmetryError
from src.core.factories.pixel_factory import PixelFactory
from src.core.interfaces.image_processor import IImageProcessor
from src.core.models.pixel import Pixel


class SymmetryProcessor(IImageProcessor):
    """Применяет симметрию N-го порядка."""

    def __init__(self, symmetry_level: int = 1) -> None:
        """Инициализировать обработчик.

        Args:
            symmetry_level: уровень симметрии (N >= 1)

        Raises:
            InvalidSymmetryError: если уровень симметрии некорректен

        """
        if symmetry_level < 1:
            raise InvalidSymmetryError(
                f"Уровень симметрии должен быть >= 1, получен {symmetry_level}"
            )

        self.symmetry_level = symmetry_level

    def process(self, pixels: list[list[Pixel]]) -> list[list[Pixel]]:
        """Применить симметрию N-го порядка.

        Args:
            pixels: исходная матрица пикселей

        Returns:
            List[List[Pixel]]: матрица с симметрией

        """
        if self.symmetry_level <= 1:
            return pixels

        height = len(pixels)
        if height == 0:
            return pixels

        width = len(pixels[0])

        # Создаем новый буфер для симметричного изображения
        result = [
            [PixelFactory.create_empty() for _ in range(width)] for _ in range(height)
        ]

        center_x = width / 2.0
        center_y = height / 2.0
        angle_step = 2 * math.pi / self.symmetry_level

        # Кэшируем тригонометрические значения для производительности
        trig_cache = [
            (math.cos(k * angle_step), math.sin(k * angle_step))
            for k in range(self.symmetry_level)
        ]

        # Обрабатываем каждый пиксель исходного изображения
        for y in range(height):
            for x in range(width):
                pixel = pixels[y][x]
                if pixel.alpha == 0:
                    continue

                dx = x - center_x
                dy = y - center_y

                # Применяем все повороты
                for cos_a, sin_a in trig_cache:
                    # Вычисляем повернутые координаты
                    x_rot = int(center_x + dx * cos_a - dy * sin_a)
                    y_rot = int(center_y + dx * sin_a + dy * cos_a)

                    # Проверяем границы
                    if 0 <= x_rot < width and 0 <= y_rot < height:
                        # Добавляем пиксель в новое положение
                        existing = result[y_rot][x_rot]
                        result[y_rot][x_rot] = Pixel(
                            r=existing.r + pixel.r,
                            g=existing.g + pixel.g,
                            b=existing.b + pixel.b,
                            alpha=existing.alpha + pixel.alpha,
                        )

        return result

    def _validate_coordinates(self, x: int, y: int, width: int, height: int) -> bool:
        """Проверить, что координаты в пределах изображения.

        Args:
            x: координата X
            y: координата Y
            width: ширина изображения
            height: высота изображения

        Returns:
            bool: True если координаты валидны

        """
        return 0 <= x < width and 0 <= y < height
