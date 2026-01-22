# src/infrastructure/renderers/thread_safe_render_buffer.py
"""Потокобезопасная реализация буфера рендеринга.
"""
import threading

from src.core.factories.pixel_factory import PixelFactory
from src.core.interfaces.render_buffer import IRenderBuffer
from src.core.models.color import Color
from src.core.models.pixel import Pixel
from src.core.models.point import Point
from src.infrastructure.coordinate_normalizers.basic_normalizer import (
    CoordinateNormalizer,
)


class ThreadSafeRenderBuffer(IRenderBuffer):
    """Потокобезопасный буфер рендеринга с блокировками."""

    def __init__(self, width: int, height: int) -> None:
        """Инициализировать потокобезопасный буфер.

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
        self._normalizer = CoordinateNormalizer(width, height)

        # Инициализируем матрицу пикселей
        self._pixels = [
            [PixelFactory.create_empty() for _ in range(width)] for _ in range(height)
        ]

        # Блокировка для потокобезопасного доступа
        self._lock = threading.RLock()  # Reentrant Lock для вложенных вызовов

    @property
    def width(self) -> int:
        """Ширина буфера в пикселях."""
        return self._width

    @property
    def height(self) -> int:
        """Высота буфера в пикселях."""
        return self._height

    def add_point(self, point: Point, color: Color) -> None:
        """Добавить точку с цветом в буфер (потокобезопасно).

        Args:
            point: координаты точки
            color: цвет точки

        """
        # Нормализуем координаты
        pixel_x, pixel_y = self._normalizer.normalize(point)

        # Проверяем границы
        if not (0 <= pixel_x < self._width and 0 <= pixel_y < self._height):
            return

        # Блокируем доступ к пикселю
        with self._lock:
            pixel = self._pixels[pixel_y][pixel_x]
            pixel.r += color.r
            pixel.g += color.g
            pixel.b += color.b
            pixel.alpha += 1.0

    def add_pixel(
        self, x: int, y: int, r: float, g: float, b: float, alpha: float = 1.0
    ) -> None:
        """Добавить значения к пикселю (потокобезопасно).

        Args:
            x: координата X
            y: координата Y
            r: значение красного канала
            g: значение зеленого канала
            b: значение синего канала
            alpha: значение альфа-канала

        """
        if not self._is_within_bounds(x, y):
            return

        with self._lock:
            pixel = self._pixels[y][x]
            pixel.r += r
            pixel.g += g
            pixel.b += b
            pixel.alpha += alpha

    def get_pixels(self) -> list[list[Pixel]]:
        """Получить копию матрицы пикселей (потокобезопасно).

        Returns:
            List[List[Pixel]]: копия матрицы пикселей

        """
        with self._lock:
            # Создаем глубокую копию для безопасности
            return [
                [Pixel(pixel.r, pixel.g, pixel.b, pixel.alpha) for pixel in row]
                for row in self._pixels
            ]

    def get_pixel_at(self, x: int, y: int) -> Pixel:
        """Получить копию пикселя по координатам.

        Args:
            x: координата X
            y: координата Y

        Returns:
            Pixel: копия пикселя

        """
        if not self._is_within_bounds(x, y):
            return PixelFactory.create_empty()

        with self._lock:
            pixel = self._pixels[y][x]
            return Pixel(pixel.r, pixel.g, pixel.b, pixel.alpha)

    def reset(self) -> None:
        """Сбросить буфер (очистить все пиксели)."""
        with self._lock:
            for y in range(self._height):
                for x in range(self._width):
                    self._pixels[y][x] = PixelFactory.create_empty()

    def merge_buffer(self, other_pixels: list[list[Pixel]]) -> None:
        """Объединить с другим буфером (для многопоточности).

        Args:
            other_pixels: матрица пикселей из другого потока/процесса

        """
        if len(other_pixels) != self._height or len(other_pixels[0]) != self._width:
            raise ValueError(
                f"Размеры не совпадают: {len(other_pixels)}x{len(other_pixels[0])} != {self._height}x{self._width}"
            )

        with self._lock:
            for y in range(self._height):
                for x in range(self._width):
                    other_pixel = other_pixels[y][x]
                    if other_pixel.alpha > 0:
                        self._pixels[y][x].r += other_pixel.r
                        self._pixels[y][x].g += other_pixel.g
                        self._pixels[y][x].b += other_pixel.b
                        self._pixels[y][x].alpha += other_pixel.alpha

    def _is_within_bounds(self, x: int, y: int) -> bool:
        """Проверить, находятся ли координаты в пределах буфера."""
        return 0 <= x < self._width and 0 <= y < self._height

    def __str__(self) -> str:
        with self._lock:
            total_hits = sum(pixel.alpha for row in self._pixels for pixel in row)
        return (
            f"ThreadSafeRenderBuffer({self._width}x{self._height}, hits={total_hits:,})"
        )
