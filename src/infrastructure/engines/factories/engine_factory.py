
"""Универсальная фабрика для создания движков.
"""

from src.core.interfaces.affine_transformer import IAffineTransformer
from src.core.interfaces.chaos_game_engine import IChaosGameEngine
from src.core.interfaces.color_provider import IColorProvider
from src.core.interfaces.engine_factory import IEngineFactory
from src.core.interfaces.render_buffer import IRenderBuffer
from src.core.interfaces.transformation import ITransformation
from src.core.models.render_config import RenderConfig


class EngineFactory(IEngineFactory):
    """Универсальная фабрика для создания движков."""

    def __init__(self, render_config: RenderConfig) -> None:
        """Инициализировать фабрику."""
        self._factories: dict[str, IEngineFactory] = {}
        self.render_config = render_config
        self._initialize_factories()

    def _initialize_factories(self) -> None:
        """Инициализировать все доступные фабрики."""
        from src.infrastructure.engines.factories.multi_process_factory import (
            MultiProcessEngineFactory,
        )
        from src.infrastructure.engines.factories.single_thread_factory import (
            SingleThreadEngineFactory,
        )

        self.register_factory("single", SingleThreadEngineFactory())
        self.register_factory(
            "multi", MultiProcessEngineFactory(render_config=self.render_config)
        )  # Добавляем многопроцессную

    def register_factory(self, engine_type: str, factory: IEngineFactory) -> None:
        """Зарегистрировать фабрику."""
        self._factories[engine_type] = factory

    def create(
        self,
        buffer: IRenderBuffer,
        affine_transformers: list[IAffineTransformer],
        transformations: list[ITransformation],
        color_provider: IColorProvider,
        weights: list[float],
        seed: float = 5.0,
    ) -> IChaosGameEngine:
        """Создать движок по умолчанию (однопоточный).
        """
        return self.create_with_type(
            engine_type="single",  # По умолчанию single
            buffer=buffer,
            affine_transformers=affine_transformers,
            transformations=transformations,
            color_provider=color_provider,
            weights=weights,
            seed=seed,
        )

    def create_with_type(
        self,
        engine_type: str,
        buffer: IRenderBuffer,
        affine_transformers: list[IAffineTransformer],
        transformations: list[ITransformation],
        color_provider: IColorProvider,
        weights: list[float],
        seed: float = 5.0,
    ) -> IChaosGameEngine:
        """Создать движок указанного типа.

        Args:
            engine_type: тип движка ('single', 'multi')
            buffer: буфер для рендеринга
            affine_transformers: список аффинных преобразований
            transformations: список трансформаций
            color_provider: провайдер цветов
            weights: веса преобразований
            seed: seed для генератора случайных чисел

        Returns:
            IChaosGameEngine: созданный движок

        """
        engine_type = engine_type.lower()

        if engine_type not in self._factories:
            available = ", ".join(sorted(self._factories.keys()))
            raise ValueError(
                f"Тип движка '{engine_type}' не поддерживается. "
                f"Доступные: {available}"
            )

        factory = self._factories[engine_type]
        return factory.create(
            buffer=buffer,
            affine_transformers=affine_transformers,
            transformations=transformations,
            color_provider=color_provider,
            weights=weights,
            seed=seed,
        )

    def get_available_engine_types(self) -> list[str]:
        """Получить список доступных типов движков."""
        return sorted(self._factories.keys())
