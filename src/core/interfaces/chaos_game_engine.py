# src/core/interfaces/chaos_game_engine.py
"""Абстрактный класс движка Chaos Game.
"""
from abc import ABC, abstractmethod

from src.core.interfaces.render_buffer import IRenderBuffer


class IChaosGameEngine(ABC):
    """Абстрактный базовый класс для движков Chaos Game."""

    @abstractmethod
    def run(self, iterations: int) -> IRenderBuffer:
        """Выполнить указанное количество итераций Chaos Game.

        Args:
            iterations: количество итераций

        Returns:
            IRenderBuffer: буфер с результатами

        """
