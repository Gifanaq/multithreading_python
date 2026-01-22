# src/core/interfaces/buffer_strategy.py
"""Интерфейс стратегии выбора типа буфера.
"""
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.core.models.render_config import RenderConfig


class IBufferStrategy(ABC):
    """Абстрактный класс стратегии выбора типа буфера."""

    @abstractmethod
    def determine_buffer_type(self, config: "RenderConfig") -> str:
        """Определить тип буфера на основе конфигурации.

        Args:
            config: конфигурация рендеринга

        Returns:
            str: тип буфера ('basic', 'thread_safe', и т.д.)

        """
