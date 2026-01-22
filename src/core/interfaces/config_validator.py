# src/core/interfaces/config_validator.py

from abc import ABC, abstractmethod

from src.core.models.render_config import RenderConfig


class IConfigValidator(ABC):
    """Валидатор конфигурации."""

    @abstractmethod
    def validate(self, config: RenderConfig) -> bool:
        """Валидация."""
