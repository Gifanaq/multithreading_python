# src/core/factories/transformation_config_factory.py
"""Фабрика для создания конфигураций трансформаций.
"""
from typing import Any

from src.core.models.transformation_config import TransformationConfig
from src.core.validators.transformation_config_validator import (
    TransformationConfigValidator,
)
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


class TransformationConfigFactory:
    """Фабрика для создания валидных конфигураций трансформаций."""

    @staticmethod
    def create(
        name: str, weight: float = 1.0, params: dict[str, Any] | None = None
    ) -> TransformationConfig:
        """Создать конфигурацию трансформации с валидацией.

        Args:
            name: имя трансформации
            weight: вес трансформации
            params: дополнительные параметры

        Returns:
            TransformationConfig: созданная конфигурация

        Raises:
            InvalidTransformationConfigError: если параметры некорректны

        """
        config = TransformationConfig(
            name=str(name),
            weight=float(weight),
            params=params.copy() if params else None,
        )

        # Валидируем
        TransformationConfigValidator.validate(config)

        return config

    @staticmethod
    def create_default(name: str) -> TransformationConfig:
        """Создать конфигурацию с параметрами по умолчанию.

        Args:
            name: имя трансформации

        Returns:
            TransformationConfig: конфигурация по умолчанию

        """
        return TransformationConfigFactory.create(name=name, weight=1.0)

    @staticmethod
    def create_from_dict(data: dict[str, Any]) -> TransformationConfig:
        """Создать конфигурацию из словаря.

        Args:
            data: словарь с данными конфигурации

        Returns:
            TransformationConfig: созданная конфигурация

        """
        return TransformationConfigFactory.create(
            name=data.get("name", ""),
            weight=data.get("weight", 1.0),
            params=data.get("params"),
        )
