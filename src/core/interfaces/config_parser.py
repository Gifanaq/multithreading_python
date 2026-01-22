# src/core/interfaces/config_parser.py
"""Абстрактный класс для парсеров конфигурации.
"""
from abc import ABC, abstractmethod

from src.core.models.render_config import RenderConfig


class IConfigParser(ABC):
    """Абстрактный базовый класс для парсеров конфигурации."""

    @abstractmethod
    def parse(
        self, source: str, existing_config: RenderConfig | None = None
    ) -> RenderConfig:
        """Распарсить конфигурацию из источника.

        Args:
            source: источник конфигурации (строка аргументов или путь к файлу)
            existing_config: существующая конфигурация для объединения

        Returns:
            RenderConfig: распарсенная конфигурация

        """
