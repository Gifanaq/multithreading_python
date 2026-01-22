# src/infrastructure/engines/factories/multi_process_factory.py
"""Фабрика для создания MultiProcessEngine.
"""

from src.core.interfaces.affine_transformer import IAffineTransformer
from src.core.interfaces.chaos_game_engine import IChaosGameEngine
from src.core.interfaces.color_provider import IColorProvider
from src.core.interfaces.engine_factory import IEngineFactory
from src.core.interfaces.render_buffer import IRenderBuffer
from src.core.interfaces.transformation import ITransformation
from src.core.models.render_config import RenderConfig
from src.infrastructure.engines.multi_thread import MultiProcessEngine


class MultiProcessEngineFactory(IEngineFactory):
    """Фабрика для создания MultiProcessEngine."""

    # ИЗМЕНЕНИЕ 1: ПРИНИМАЕМ RenderConfig (или threads)
    def __init__(self, render_config: RenderConfig, chunk_size: int = 1000) -> None:
        """Инициализировать фабрику.
        """
        self.chunk_size = chunk_size
        self.user_threads = render_config.threads  # <-- СОХРАНЯЕМ ЗНАЧЕНИЕ 4

        # Опционально: можно сохранить ссылку на RenderConfig, если понадобится больше данных
        self.render_config = render_config

    def create(
        self,
        buffer: IRenderBuffer,
        affine_transformers: list[IAffineTransformer],
        transformations: list[ITransformation],
        color_provider: IColorProvider,
        weights: list[float],
        seed: float = 5.0,
    ) -> IChaosGameEngine:
        """Создать MultiProcessEngine.
        """
        num_processes_to_use = self.user_threads



        return MultiProcessEngine(
            buffer=buffer,
            affine_transformers=affine_transformers,
            transformations=transformations,
            color_provider=color_provider,
            weights=weights,
            num_processes=num_processes_to_use,
            seed=seed,
            chunk_size=self.chunk_size,
        )

