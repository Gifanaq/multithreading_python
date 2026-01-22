# src/core/validators/affine_params_validator.py
"""Валидатор аффинных параметров."""
import math

from src.core.exceptions import InvalidAffineParamsError
from src.core.models.affine_params import AffineParams


class AffineParamsValidator:
    """Валидатор аффинных параметров."""

    @staticmethod
    def validate(params: AffineParams) -> None:
        """Валидировать аффинные параметры.

        Raises:
            InvalidAffineParamsError: если параметры некорректны

        """
        AffineParamsValidator._validate_param(params.a, "a")
        AffineParamsValidator._validate_param(params.b, "b")
        AffineParamsValidator._validate_param(params.c, "c")
        AffineParamsValidator._validate_param(params.d, "d")
        AffineParamsValidator._validate_param(params.e, "e")
        AffineParamsValidator._validate_param(params.f, "f")

    @staticmethod
    def _validate_param(value: float, name: str) -> None:
        """Валидировать один параметр."""
        if not isinstance(value, (int | float)):
            raise InvalidAffineParamsError(
                f"Параметр '{name}' должен быть числом, получен {type(value)}"
            )
        if not math.isfinite(value):
            raise InvalidAffineParamsError(
                f"Параметр '{name}' должен быть конечным числом, получено {value}"
            )
