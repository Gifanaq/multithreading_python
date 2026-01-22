# src/infrastructure/strategies/thread_aware_buffer_strategy.py
"""Стратегия выбора буфера на основе потоков и размера задачи.
"""
from typing import Any

from src.core.interfaces.buffer_strategy import IBufferStrategy
from src.core.models.render_config import RenderConfig
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


class ThreadAwareBufferStrategy(IBufferStrategy):
    """Умная стратегия выбора буфера.

    Учитывает количество потоков и размер задачи.
    """

    def __init__(
        self,
        memory_threshold_mb: float = 100.0,
        use_thread_safe_for_small: bool = False,
    ) -> None:
        """Инициализировать стратегию.

        Args:
            memory_threshold_mb: порог памяти в MB для thread_safe
            use_thread_safe_for_small: использовать thread_safe для маленьких задач?

        """
        self.memory_threshold_mb = memory_threshold_mb
        self.use_thread_safe_for_small = use_thread_safe_for_small

    def determine_buffer_type(self, config: RenderConfig) -> str:
        """Определить тип буфера.

        Returns:
            str: 'basic' или 'thread_safe'

        """
        # Рассчитываем метрики
        metrics = self._calculate_metrics(config)

        # Принимаем решение
        buffer_type = self._make_decision(config, metrics)

        

        return buffer_type

    def _calculate_metrics(self, config: RenderConfig) -> dict[str, Any]:
        """Рассчитать метрики для выбора буфера.

        Returns:
            Dict[str, Any]: метрики

        """
        total_pixels = config.width * config.height

        # 1. Расчет памяти (пиксель = 4 float * 8 bytes = 32 bytes)
        memory_bytes = total_pixels * 32  # 4 канала * 8 bytes
        memory_mb = memory_bytes / (1024 * 1024)

        # 2. Плотность потоков (threads per megapixel)
        megapixels = total_pixels / 1_000_000
        threads_per_megapixel = config.threads / max(0.1, megapixels)

        # 3. Ожидаемое количество операций в секунду
        # Предполагаем 1M операций/сек на ядро
        expected_ops_per_thread = 1_000_000
        total_expected_ops = config.threads * expected_ops_per_thread

        return {
            "total_pixels": total_pixels,
            "memory_mb": memory_mb,
            "megapixels": megapixels,
            "threads_per_megapixel": threads_per_megapixel,
            "total_expected_ops": total_expected_ops,
            "contention_risk": threads_per_megapixel > 10.0,  # Высокий риск contention
        }

    def _make_decision(self, config: RenderConfig, metrics: dict[str, Any]) -> str:
        """Принять решение на основе метрик.

        Returns:
            str: тип буфера

        """
        # Правило 1: Если только 1 поток → basic
        if config.threads == 1:
            return "basic"

        # Правило 2: Если маленькая задача и не указано иное → basic
        if metrics["total_pixels"] < 1000 and not self.use_thread_safe_for_small:
            return "basic"

        # Правило 3: Если высокий риск contention → thread_safe
        if metrics["contention_risk"]:
            return "thread_safe"

        # Правило 4: Если много памяти → thread_safe может быть медленнее
        if metrics["memory_mb"] > self.memory_threshold_mb:
            logger.debug(
                f"Большой буфер ({metrics['memory_mb']:.1f}MB), "
                f"использую thread_safe с осторожностью"
            )
            return "thread_safe"

        # По умолчанию для многопоточности используем thread_safe
        return "thread_safe"




    def get_metrics_for_config(self, config: RenderConfig) -> dict[str, Any]:
        """Получить метрики для конфигурации.

        Args:
            config: конфигурация

        Returns:
            Dict[str, Any]: метрики

        """
        return self._calculate_metrics(config)
