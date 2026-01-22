# src/core/validators/transformation_config_validator.py
"""Валидатор конфигурации трансформации."""
import math
from typing import Any

from src.core.exceptions import InvalidTransformationConfigError
from src.core.models.transformation_config import TransformationConfig


class TransformationConfigValidator:
    """Валидатор конфигурации трансформации."""

    @staticmethod
    def validate(config: TransformationConfig) -> None:
        """Валидировать конфигурацию трансформации.

        Raises:
            InvalidTransformationConfigError: если конфигурация некорректна

        """
        TransformationConfigValidator._validate_name(config.name)
        TransformationConfigValidator._validate_weight(config.weight)
        if config.params is not None:
            TransformationConfigValidator._validate_params(config.params)

    @staticmethod
    def _validate_name(name: str) -> None:
        """Валидировать имя трансформации."""
        if not isinstance(name, str):
            raise InvalidTransformationConfigError(
                f"Имя трансформации должно быть строкой, получен {type(name)}"
            )
        if not name.strip():
            raise InvalidTransformationConfigError(
                "Имя трансформации не может быть пустым"
            )

    @staticmethod
    def _validate_weight(weight: float) -> None:
        """Валидировать вес трансформации."""
        if not isinstance(weight, (int  | float)):
            raise InvalidTransformationConfigError(
                f"Вес должен быть числом, получен {type(weight)}"
            )
        if weight <= 0:
            raise InvalidTransformationConfigError(
                f"Вес должен быть > 0, получен {weight}"
            )
        if not math.isfinite(weight):
            raise InvalidTransformationConfigError(
                f"Вес должен быть конечным числом, получено {weight}"
            )

    @staticmethod
    def _validate_params(params: dict[str, Any]) -> None:
        """Валидировать параметры трансформации."""
        if not isinstance(params, dict):
            raise InvalidTransformationConfigError(
                f"Параметры должны быть словарём, получен {type(params)}"
            )
        # Проверяем, что ключи - строки
        for key in params:
            if not isinstance(key, str):
                raise InvalidTransformationConfigError(
                    f"Ключи параметров должны быть строками, получен {type(key)}"
                )
