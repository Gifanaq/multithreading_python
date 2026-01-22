# src/core/validators/render_settings_validator.py
"""Валидатор настроек рендеринга.
"""
import math

from src.core.exceptions import (
    InvalidGammaError,
    InvalidSymmetryError,
    InvalidVibrancyError,
)
from src.core.models.render_settings import RenderSettings


class RenderSettingsValidator:
    """Валидатор настроек рендеринга."""

    @staticmethod
    def validate(settings: RenderSettings) -> None:
        """Валидировать настройки рендеринга.

        Raises:
            InvalidGammaError: если гамма некорректна
            InvalidSymmetryError: если уровень симметрии некорректен
            InvalidVibrancyError: если насыщенность некорректна

        """
        RenderSettingsValidator._validate_gamma(settings.gamma)
        RenderSettingsValidator._validate_vibrancy(settings.vibrancy)
        RenderSettingsValidator._validate_symmetry(settings.symmetry_level)

    @staticmethod
    def _validate_gamma(gamma: float | None) -> None:
        """Валидировать значение гаммы."""
        if gamma is None:
            return

        if not isinstance(gamma, (int | float)):
            raise InvalidGammaError(f"Гамма должна быть числом, получен {type(gamma)}")

        if gamma <= 0:
            raise InvalidGammaError(f"Гамма должна быть > 0, получена {gamma}")

        if not math.isfinite(gamma):
            raise InvalidGammaError(
                f"Гамма должна быть конечным числом, получено {gamma}"
            )

    @staticmethod
    def _validate_vibrancy(vibrancy: float) -> None:
        """Валидировать значение насыщенности."""
        if not isinstance(vibrancy, (int | float)):
            raise InvalidVibrancyError(
                f"Насыщенность должна быть числом, получен {type(vibrancy)}"
            )

        if not 0.0 <= vibrancy <= 1.0:
            raise InvalidVibrancyError(
                f"Насыщенность должна быть в диапазоне [0, 1], получена {vibrancy}"
            )

        if not math.isfinite(vibrancy):
            raise InvalidVibrancyError(
                f"Насыщенность должна быть конечным числом, получено {vibrancy}"
            )

    @staticmethod
    def _validate_symmetry(level: int) -> None:
        """Валидировать уровень симметрии."""
        if not isinstance(level, int):
            raise InvalidSymmetryError(
                f"Уровень симметрии должен быть целым числом, получен {type(level)}"
            )

        if level < 1:
            raise InvalidSymmetryError(
                f"Уровень симметрии должен быть >= 1, получен {level}"
            )
