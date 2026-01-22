# src/core/validators/pixel_validator.py
"""Валидатор пикселей."""
import math

from src.core.exceptions import InvalidPixelError
from src.core.models.pixel import Pixel


class PixelValidator:
    """Валидатор пикселей."""

    @staticmethod
    def validate(pixel: Pixel) -> None:
        """Валидировать пиксель.

        Raises:
            InvalidPixelError: если пиксель некорректен

        """
        PixelValidator._validate_color_component(pixel.r, "r")
        PixelValidator._validate_color_component(pixel.g, "g")
        PixelValidator._validate_color_component(pixel.b, "b")
        PixelValidator._validate_alpha(pixel.alpha)

    @staticmethod
    def _validate_color_component(value: float, name: str) -> None:
        """Валидировать компонент цвета."""
        if not isinstance(value, (int | float)):
            raise InvalidPixelError(
                f"Компонент '{name}' должен быть числом, получен {type(value)}"
            )
        if not math.isfinite(value):
            raise InvalidPixelError(
                f"Компонент '{name}' должен быть конечным числом, получено {value}"
            )
        if value < 0:
            raise InvalidPixelError(
                f"Компонент '{name}' не может быть отрицательным, получен {value}"
            )

    @staticmethod
    def _validate_alpha(value: float) -> None:
        """Валидировать альфа-канал."""
        if not isinstance(value, (int | float)):
            raise InvalidPixelError(f"Alpha должен быть числом, получен {type(value)}")
        if not math.isfinite(value):
            raise InvalidPixelError(
                f"Alpha должен быть конечным числом, получено {value}"
            )
        if value < 0:
            raise InvalidPixelError(
                f"Alpha не может быть отрицательным, получен {value}"
            )
