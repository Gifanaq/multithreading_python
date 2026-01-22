# src/core/interfaces/render_buffer.py
"""Абстрактный класс буфера рендеринга.
"""
from abc import ABC, abstractmethod

from src.core.models.color import Color
from src.core.models.pixel import Pixel
from src.core.models.point import Point


class IRenderBuffer(ABC):
    """Абстрактный базовый класс для буферов рендеринга."""

    @property
    @abstractmethod
    def width(self) -> int:
        """Ширина буфера в пикселях.

        Returns:
            int: ширина

        """

    @property
    @abstractmethod
    def height(self) -> int:
        """Высота буфера в пикселях.

        Returns:
            int: высота

        """

    @abstractmethod
    def add_point(self, point: Point, color: Color) -> None:
        """Добавить точку с цветом в буфер.

        Args:
            point: координаты точки
            color: цвет точки

        """

    @abstractmethod
    def get_pixels(self) -> list[list[Pixel]]:
        """Получить матрицу пикселей.

        Returns:
            List[List[Pixel]]: матрица пикселей размером height x width

        """

    @abstractmethod
    def reset(self) -> None:
        """Сбросить буфер (очистить все пиксели)."""
