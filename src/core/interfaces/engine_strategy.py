# src/core/interfaces/engine_strategy.py
from abc import ABC, abstractmethod

from src.core.models.render_config import RenderConfig


class IEngineStrategy(ABC):
    """Стратегия выбора типа движка."""

    @abstractmethod
    def determine_engine_type(self, config: RenderConfig) -> str:
        """Определение типа движка."""


# src/infrastructure/strategies/smart_engine_strategy.py
class SmartEngineStrategy(IEngineStrategy):
    """Умная стратегия выбора движка."""

    def __init__(
        self, min_iterations_for_multi: int = 10000, min_pixels_for_multi: int = 250000
    ) -> None:
        """Инициализация."""
        self.min_iterations = min_iterations_for_multi
        self.min_pixels = min_pixels_for_multi

    def determine_engine_type(self, config: RenderConfig) -> str:
        """Основа умного выбора."""
        use_multi = (
            config.threads > 1
            and config.iteration_count >= self.min_iterations
            and (config.width * config.height) >= self.min_pixels
        )
        return "multi" if use_multi else "single"
