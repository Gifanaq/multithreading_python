# src/core/validators/color_validator.py
"""Валидатор цветов."""
import math

from src.core.exceptions import InvalidColorError
from src.core.models.color import Color


class ColorValidator:
    """Валидатор цветов."""

    @staticmethod
    def validate(color: Color) -> None:
        """Валидировать цвет.

        Raises:
            InvalidColorError: если цвет некорректен

        """
        ColorValidator._validate_channel(color.r, "r")
        ColorValidator._validate_channel(color.g, "g")
        ColorValidator._validate_channel(color.b, "b")

    @staticmethod
    def _validate_channel(value: float, name: str) -> None:
        """Валидировать цветовой канал."""
        if not isinstance(value, (int | float)):
            raise InvalidColorError(
                f"Канал '{name}' должен быть числом, получен {type(value)}"
            )
        if not 0.0 <= value <= 1.0:
            raise InvalidColorError(
                f"Канал '{name}' должен быть в диапазоне [0, 1], получен {value}"
            )
        if not math.isfinite(value):
            raise InvalidColorError(
                f"Канал '{name}' должен быть конечным числом, получено {value}"
            )
