# src/infrastructure/renderers/render_buffer.py
"""Чистая реализация буфера рендеринга.

Отвечает ТОЛЬКО за хранение и предоставление пикселей.
"""

from src.core.factories.pixel_factory import PixelFactory
from src.core.interfaces.render_buffer import IRenderBuffer
from src.core.models.color import Color
from src.core.models.pixel import Pixel
from src.core.models.point import Point


class RenderBuffer(IRenderBuffer):
    """Буфер рендеринга - хранит матрицу пикселей."""

    def __init__(self, width: int, height: int) -> None:
        """Инициализировать буфер.

        Args:
            width: ширина в пикселях
            height: высота в пикселях

        Raises:
            ValueError: если размеры некорректны

        """
        if width <= 0 or height <= 0:
            raise ValueError(f"Размеры должны быть положительными: {width}x{height}")

        self._width = width
        self._height = height

        # Инициализируем матрицу пикселей
        self._pixels = [
            [PixelFactory.create_empty() for _ in range(width)] for _ in range(height)
        ]

    @property
    def width(self) -> int:
        """Ширина буфера в пикселях."""
        return self._width

    @property
    def height(self) -> int:
        """Высота буфера в пикселях."""
        return self._height

    def add_point(self, point: Point, color: Color) -> None:
        """Добавить точку в буфер."""
        x_norm = (point.x + 1) * 0.5
        y_norm = (point.y + 1) * 0.5

        px = int(x_norm * (self.width - 1))
        py = int(y_norm * (self.height - 1))

        if self._is_within_bounds(px, py):
            pixel = self._pixels[py][px]

            # УСРЕДНЕНИЕ как в псевдокоде, а не сложение!
            if pixel.alpha == 0:  # Первый раз
                pixel.r = color.r
                pixel.g = color.g
                pixel.b = color.b
            else:  # Не первый раз - усредняем
                pixel.r = (pixel.r + color.r) / 2
                pixel.g = (pixel.g + color.g) / 2
                pixel.b = (pixel.b + color.b) / 2

            pixel.alpha += 1.0  # Счетчик попаданий



    def add_pixel(
        self, x: int, y: int, r: float, g: float, b: float, alpha: float = 1.0
    ) -> None:
        """Добавить значения к пикселю.

        Args:
            x: координата X
            y: координата Y
            r: значение красного канала
            g: значение зеленого канала
            b: значение синего канала
            alpha: значение альфа-канала (количество попаданий)

        """
        if self._is_within_bounds(x, y):
            pixel = self._pixels[y][x]
            pixel.r += r
            pixel.g += g
            pixel.b += b
            pixel.alpha += alpha

    def get_pixels(self) -> list[list[Pixel]]:
        """Получить матрицу пикселей.

        Returns:
            List[List[Pixel]]: матрица пикселей размером height x width

        """
        return self._pixels

    def get_pixel_at(self, x: int, y: int) -> Pixel:
        """Получить пиксель по координатам.

        Args:
            x: координата X
            y: координата Y

        Returns:
            Pixel: пиксель в указанной позиции

        """
        if self._is_within_bounds(x, y):
            return self._pixels[y][x]
        return PixelFactory.create_empty()

    def reset(self) -> None:
        """Сбросить буфер (очистить все пиксели)."""
        for y in range(self.height):
            for x in range(self.width):
                self._pixels[y][x] = PixelFactory.create_empty()

    def _is_within_bounds(self, x: int, y: int) -> bool:
        """Проверить, находятся ли координаты в пределах буфера.

        Args:
            x: координата X
            y: координата Y

        Returns:
            bool: True если координаты в пределах

        """
        return 0 <= x < self.width and 0 <= y < self.height

    def __str__(self) -> str:
        return f"RenderBuffer({self.width}x{self.height})"
