# src/core/interfaces/image_processor.py
"""Абстрактный класс для обработки изображений.
"""
from abc import ABC, abstractmethod

from src.core.models.pixel import Pixel


class IImageProcessor(ABC):
    """Абстрактный базовый класс для обработчиков изображений."""

    @abstractmethod
    def process(self, pixels: list[list[Pixel]]) -> list[list[Pixel]]:
        """Обработать матрицу пикселей.

        Args:
            pixels: входная матрица пикселей

        Returns:
            List[List[Pixel]]: обработанная матрица

        """
