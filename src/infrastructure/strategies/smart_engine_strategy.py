# src/infrastructure/strategies/smart_engine_strategy.py
"""Умная стратегия выбора движка с расчетом метрик.
"""

from typing import Any

from src.core.interfaces.engine_strategy import IEngineStrategy
from src.core.models.render_config import RenderConfig
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


class SmartEngineStrategy(IEngineStrategy):
    """Умная стратегия выбора движка с расчетом ожидаемого ускорения.
    """

    def __init__(
        self,
        min_iterations_for_multi: int = 10000,
        min_pixels_for_multi: int = 500 * 500,  # 250K пикселей
        min_speedup_factor: float = 1.2,
        parallel_fraction: float = 0.8,
        overhead_factor: float = 0.7,
    ) -> None:
        """Инициализировать стратегию.

        Args:
            min_iterations_for_multi: минимальные итерации для multi
            min_pixels_for_multi: минимальный размер изображения
            min_speedup_factor: минимальный ожидаемый speedup
            parallel_fraction: предполагаемая доля параллельного кода (0-1)
            overhead_factor: фактор накладных расходов (0-1)

        """
        self.min_iterations = min_iterations_for_multi
        self.min_pixels = min_pixels_for_multi
        self.min_speedup = min_speedup_factor
        self.parallel_fraction = parallel_fraction
        self.overhead_factor = overhead_factor

    def determine_engine_type(self, config: RenderConfig) -> str:
        """Определить оптимальный тип движка с расчетом метрик.

        Returns:
            str: 'multi' или 'single'

        """
        # Рассчитываем метрики
        metrics = self._calculate_metrics(config)

        # Принимаем решение на основе метрик
        engine_type = self._make_decision(config, metrics)

        # Логируем решение
        self._log_decision(config, metrics, engine_type)

        return engine_type

    def _calculate_metrics(self, config: RenderConfig) -> dict[str, Any]:
        """Рассчитать метрики для принятия решения.

        Returns:
            Dict[str, Any]: словарь с метриками

        """
        total_pixels = config.width * config.height

        # 1. Плотность итераций (iterations per pixel)
        iterations_per_pixel = config.iteration_count / max(1, total_pixels)

        # 2. Ожидаемый speedup по закону Амдала
        theoretical_speedup = self._calculate_amdahl_speedup(config.threads)

        # 3. Эффективный speedup с учетом накладных расходов
        effective_speedup = theoretical_speedup * self.overhead_factor

        # 4. Отношение итераций к минимальному порогу
        iterations_ratio = config.iteration_count / self.min_iterations

        # 5. Отношение пикселей к минимальному порогу
        pixels_ratio = total_pixels / self.min_pixels

        return {
            "total_pixels": total_pixels,
            "iterations_per_pixel": iterations_per_pixel,
            "theoretical_speedup": theoretical_speedup,
            "effective_speedup": effective_speedup,
            "iterations_ratio": iterations_ratio,
            "pixels_ratio": pixels_ratio,
            "parallel_fraction": self.parallel_fraction,
            "overhead_factor": self.overhead_factor,
        }

    def _calculate_amdahl_speedup(self, num_threads: int) -> float:
        """Рассчитать теоретический speedup по закону Амдала.

        Args:
            num_threads: количество потоков

        Returns:
            float: теоретический speedup

        """
        if num_threads <= 1:
            return 1.0

        # Закон Амдала: S = 1 / ((1 - P) + P/N)
        # где P - parallel fraction, N - threads
        serial_fraction = 1.0 - self.parallel_fraction
        return 1.0 / (serial_fraction + (self.parallel_fraction / num_threads))

    def _make_decision(self, config: RenderConfig, metrics: dict[str, Any]) -> str:
        """Принять решение на основе метрик.

        Returns:
            str: 'multi' или 'single'

        """
        # Базовые проверки
        if config.threads <= 1:
            return "single"

        # Проверка минимальных требований
        if config.iteration_count < self.min_iterations:
            return "single"

        if metrics["total_pixels"] < self.min_pixels:
            return "single"

        # Проверка ожидаемого speedup
        if metrics["effective_speedup"] < self.min_speedup:
            return "single"

        # Проверка плотности итераций
        # Если слишком много итераций на пиксель, overhead может быть большим
        if metrics["iterations_per_pixel"] > 100:  # Эмпирический порог
            logger.debug(
                f"Высокая плотность итераций: {metrics['iterations_per_pixel']:.1f}"
            )
            # Можно добавить дополнительную логику

        return "multi"

    def _log_decision(
        self, config: RenderConfig, metrics: dict[str, Any], engine_type: str
    ) -> None:
        """Записать решение в логи."""
        decision_info = (
            f"Решение движка: {engine_type}\n"
            f"  Threads: {config.threads}\n"
            f"  Итерации: {config.iteration_count:,} (ratio: {metrics['iterations_ratio']:.2f})\n"
            f"  Пиксели: {metrics['total_pixels']:,} (ratio: {metrics['pixels_ratio']:.2f})\n"
            f"  Итераций/пиксель: {metrics['iterations_per_pixel']:.2f}\n"
            f"  Теоретический speedup: {metrics['theoretical_speedup']:.2f}x\n"
            f"  Эффективный speedup: {metrics['effective_speedup']:.2f}x\n"
            f"  Минимальный требуемый: {self.min_speedup:.2f}x"
        )

        if engine_type == "multi":
            logger.info(f"Выбран MULTI движок:\n{decision_info}")
        else:
            logger.debug(f"Выбран SINGLE движок:\n{decision_info}")

    def get_metrics_for_config(self, config: RenderConfig) -> dict[str, Any]:
        """Получить метрики для конфигурации (для отладки/мониторинга).

        Args:
            config: конфигурация

        Returns:
            Dict[str, Any]: метрики

        """
        return self._calculate_metrics(config)
