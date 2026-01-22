# src/core/interfaces/fractal_service.py
"""Абстрактный класс сервиса для генерации фракталов.
"""
from abc import ABC, abstractmethod

from src.core.models.render_config import RenderConfig


class IFractalService(ABC):
    """Абстрактный базовый класс для сервисов генерации фракталов."""

    @abstractmethod
    def generate_fractal(self, config: RenderConfig) -> None:
        """Сгенерировать фрактал по конфигурации.

        Args:
            config: конфигурация рендеринга

        Raises:
            FractalGenerationError: если не удалось сгенерировать фрактал

        """
