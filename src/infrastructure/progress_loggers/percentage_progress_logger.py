# src/infrastructure/progress_loggers/percentage_progress_logger.py
"""Логирование прогресса в процентах.
"""

import time

from src.core.interfaces.progress_logger import IProgressLogger
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


class PercentageProgressLogger(IProgressLogger):
    """Логирование прогресса каждые X процентов.
    """

    def __init__(self, log_interval_percent: float = 10.0) -> None:
        """Инициализировать логгер прогресса.

        Args:
            log_interval_percent: интервал логирования в процентах

        """
        self.log_interval_percent = log_interval_percent
        self.start_time = None
        self.total_iterations = 0
        self.log_threshold = 0

    def start(self, total_iterations: int) -> None:
        """Начать логирование прогресса.

        Args:
            total_iterations: общее количество итераций

        """
        self.total_iterations = total_iterations
        self.start_time = time.time()
        self.log_threshold = max(
            1, int(total_iterations * self.log_interval_percent / 100)
        )

        logger.info(f"Начало выполнения: {total_iterations} итераций")

    def update(self, current_iteration: int) -> None:
        """Обновить прогресс.

        Args:
            current_iteration: текущая итерация

        """
        if current_iteration % self.log_threshold == 0:
            progress_percent = current_iteration / self.total_iterations * 100

            # Рассчитываем оставшееся время
            elapsed = time.time() - self.start_time
            if progress_percent > 0:
                estimated_total = elapsed / (progress_percent / 100)
                remaining = estimated_total - elapsed
                time_str = f", осталось ~{remaining:.1f}с"
            else:
                time_str = ""

            logger.info(
                f"Прогресс: {progress_percent:.1f}% ({current_iteration}/{self.total_iterations}){time_str}"
            )

    def finish(self) -> None:
        """Завершить логирование прогресса."""
        if self.start_time:
            elapsed = time.time() - self.start_time
            logger.info(f"Выполнение завершено за {elapsed:.2f} секунд")
