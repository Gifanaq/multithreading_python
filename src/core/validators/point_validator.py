# src/core/validators/point_validator.py
"""Валидатор точек."""
import math

from src.core.exceptions import InvalidPointError
from src.core.models.point import Point


class PointValidator:
    """Валидатор точек."""

    @staticmethod
    def validate(point: Point) -> None:
        """Валидировать точку.

        Raises:
            InvalidPointError: если точка некорректна

        """
        PointValidator._validate_coordinate(point.x, "x")
        PointValidator._validate_coordinate(point.y, "y")

    @staticmethod
    def _validate_coordinate(value:  float, name: str) -> None:
        """Валидировать координату."""
        if not isinstance(value, ( float)):
            raise InvalidPointError(
                f"Координата '{name}' должна быть числом, получен {type(value)}"
            )
        if not math.isfinite(value):
            raise InvalidPointError(
                f"Координата '{name}' должна быть конечным числом, получено {value}"
            )
