# src/core/interfaces/statistics_logger.py
"""Интерфейс логгера статистики.
"""
from abc import ABC, abstractmethod

from src.core.interfaces.render_buffer import IRenderBuffer
from src.core.models.render_config import RenderConfig


class IStatisticsLogger(ABC):
    """Абстрактный класс логгера статистики."""

    @abstractmethod
    def log_statistics(
        self, buffer: IRenderBuffer, elapsed_time: float, config: RenderConfig
    ) -> None:
        """Записать статистику в логи.

        Args:
            buffer: буфер рендеринга
            elapsed_time: затраченное время в секундах
            config: конфигурация рендеринга

        """
