# src/infrastructure/renderers/render_buffer_adapter.py
"""Адаптер для использования RenderBuffer с CoordinateNormalizer и BufferStatistics.
"""


from src.core.models.color import Color
from src.core.models.pixel import Pixel
from src.core.models.point import Point
from src.infrastructure.buffer_statistics.basic_statistics import BufferStatistics
from src.infrastructure.coordinate_normalizers.basic_normalizer import (
    CoordinateNormalizer,
)
from src.infrastructure.renderers.render_buffer import RenderBuffer


class RenderBufferAdapter:
    """Адаптер, который объединяет RenderBuffer, CoordinateNormalizer и BufferStatistics.
    """

    def __init__(self, width: int, height: int) -> None:
        """Инициализировать адаптер.

        Args:
            width: ширина буфера
            height: высота буфера

        """
        self.buffer = RenderBuffer(width, height)
        self.normalizer = CoordinateNormalizer(width, height)
        self.statistics = BufferStatistics()

    def add_point(self, point: Point, color: Color) -> None:
        """Добавить точку с цветом в буфер.

        Args:
            point: координаты точки (в диапазоне [-1, 1])
            color: цвет точки

        """
        pixel_x, pixel_y = self.normalizer.normalize(point)
        self.buffer.add_pixel(pixel_x, pixel_y, color.r, color.g, color.b, 1.0)

    def get_pixels(self) ->  list[list[Pixel]]:
        """Получить матрицу пикселей."""
        return self.buffer.get_pixels()

    def get_statistics(self) -> dict:
        """Получить статистику буфера."""
        return self.statistics.calculate(
            self.buffer.get_pixels(), self.buffer.width, self.buffer.height
        )

    @property
    def width(self) -> int:
        """Ширина буфера."""
        return self.buffer.width

    @property
    def height(self) -> int:
        """Высота буфера."""
        return self.buffer.height

    def reset(self) -> None:
        """Сбросить буфер."""
        self.buffer.reset()

    def __str__(self) -> str:
        stats = self.get_statistics()
        return (
            f"RenderBufferAdapter({self.width}x{self.height}, "
            f"hits={stats['total_hits']:,})"
        )
