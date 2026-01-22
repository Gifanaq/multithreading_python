# src/infrastructure/engines/factories/single_thread_factory.py
"""Фабрика для создания SingleThreadEngine.
"""


from src.core.interfaces.affine_transformer import IAffineTransformer
from src.core.interfaces.chaos_game_engine import IChaosGameEngine
from src.core.interfaces.color_provider import IColorProvider
from src.core.interfaces.engine_factory import IEngineFactory
from src.core.interfaces.render_buffer import IRenderBuffer
from src.core.interfaces.transformation import ITransformation
from src.infrastructure.color_blenders.average_color_blender import AverageColorBlender
from src.infrastructure.engines.single_thread import SingleThreadEngine
from src.infrastructure.progress_loggers.percentage_progress_logger import (
    PercentageProgressLogger,
)
from src.infrastructure.transform_selectors.weighted_selector import (
    WeightedTransformSelector,
)
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


class SingleThreadEngineFactory(IEngineFactory):
    """Фабрика для создания SingleThreadEngine.

    Реализует паттерн "Фабричный метод".
    """

    def __init__(self, log_interval_percent: float = 10.0) -> None:
        """Инициализировать фабрику.

        Args:
            log_interval_percent: интервал логирования прогресса в процентах

        """
        self.log_interval_percent = log_interval_percent

    def create(
        self,
        buffer: IRenderBuffer,
        affine_transformers: list[IAffineTransformer],
        transformations: list[ITransformation],
        color_provider: IColorProvider,
        weights: list[float],
        seed: float = 5.0,
    ) -> IChaosGameEngine:
        """Создать SingleThreadEngine.

        Args:
            buffer: буфер для рендеринга
            affine_transformers: список аффинных преобразований
            transformations: список трансформаций
            color_provider: провайдер цветов
            weights: веса преобразований
            seed: seed для генератора случайных чисел

        Returns:
            IChaosGameEngine: созданный движок

        """
        # Создаем селектор трансформаций
        transform_selector = WeightedTransformSelector(weights, seed)

        # Создаем смеситель цветов
        color_blender = AverageColorBlender()

        # Создаем логгер прогресса
        progress_logger = PercentageProgressLogger(self.log_interval_percent)



        return SingleThreadEngine(
            buffer=buffer,
            affine_transformers=affine_transformers,
            transformations=transformations,
            color_provider=color_provider,
            transform_selector=transform_selector,
            color_blender=color_blender,
            progress_logger=progress_logger,
            seed=seed,
        )

