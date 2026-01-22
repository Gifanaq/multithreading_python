# src/core/interfaces/progress_logger.py
"""Интерфейс для логирования прогресса выполнения.
"""
from abc import ABC, abstractmethod


class IProgressLogger(ABC):
    """Абстрактный класс для логирования прогресса выполнения."""

    @abstractmethod
    def start(self, total_iterations: int) -> None:
        """Начать логирование прогресса.

        Args:
            total_iterations: общее количество итераций

        """

    @abstractmethod
    def update(self, current_iteration: int) -> None:
        """Обновить прогресс.

        Args:
            current_iteration: текущая итерация

        """

    @abstractmethod
    def finish(self) -> None:
        """Завершить логирование прогресса.
        """
