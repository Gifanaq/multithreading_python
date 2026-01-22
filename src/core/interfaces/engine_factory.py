# src/core/interfaces/engine_factory.py
"""Абстрактный класс фабрики движков.
"""
from abc import ABC, abstractmethod

from src.core.interfaces.affine_transformer import IAffineTransformer
from src.core.interfaces.chaos_game_engine import IChaosGameEngine
from src.core.interfaces.color_provider import IColorProvider
from src.core.interfaces.render_buffer import IRenderBuffer
from src.core.interfaces.transformation import ITransformation


class IEngineFactory(ABC):
    """Абстрактный базовый класс для фабрик движков."""

    @abstractmethod
    def create(
        self,
        buffer: IRenderBuffer,
        affine_transformers: list[IAffineTransformer],
        transformations: list[ITransformation],
        color_provider: IColorProvider,
        weights: list[float],
        seed: float = 5.0,
    ) -> IChaosGameEngine:
        """Создать движок Chaos Game.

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
