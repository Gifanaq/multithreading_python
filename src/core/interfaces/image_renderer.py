# src/core/interfaces/image_renderer.py
"""Абстрактный класс рендерера изображений.
"""
from abc import ABC, abstractmethod

from src.core.interfaces.render_buffer import IRenderBuffer


class IImageRenderer(ABC):
    """Абстрактный базовый класс для рендереров изображений."""

    @abstractmethod
    def render(self, buffer: IRenderBuffer, output_path: str) -> None:
        """Преобразовать буфер в изображение и сохранить.

        Args:
            buffer: буфер рендеринга
            output_path: путь для сохранения файла

        Raises:
            RenderingError: если не удалось создать изображение

        """
