# src/core/factories/pixel_factory.py
"""Фабрика пикселей."""
from src.core.models.pixel import Pixel
from src.core.validators.pixel_validator import PixelValidator


class PixelFactory:
    """Фабрика для создания пикселей."""

    @staticmethod
    def create_empty() -> Pixel:
        """Создать пустой пиксель.

        Returns:
            Pixel: пустой пиксель

        """
        pixel = Pixel(r=0.0, g=0.0, b=0.0, alpha=0.0)
        PixelValidator.validate(pixel)
        return pixel

    @staticmethod
    def create(
        r: float = 0.0, g: float = 0.0, b: float = 0.0, alpha: float = 0.0
    ) -> Pixel:
        """Создать пиксель с указанными значениями.

        Args:
            r: красный канал
            g: зелёный канал
            b: синий канал
            alpha: альфа-канал (количество попаданий)

        Returns:
            Pixel: созданный пиксель

        Raises:
            InvalidPixelError: если значения некорректны

        """
        pixel = Pixel(r=float(r), g=float(g), b=float(b), alpha=float(alpha))
        PixelValidator.validate(pixel)
        return pixel
