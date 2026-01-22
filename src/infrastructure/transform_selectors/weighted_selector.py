# src/infrastructure/transform_selectors/weighted_selector.py
"""Выбор трансформаций по весам.
"""
import bisect
import random

from src.core.interfaces.transform_selector import ITransformSelector


class WeightedTransformSelector(ITransformSelector):
    """Выбор трансформаций с учётом весов.
    """

    def __init__(self, weights: list[float], seed: float = 5.0) -> None:
        """Инициализировать селектор.

        Args:
            weights: веса трансформаций
            seed: seed для генератора случайных чисел

        """
        self.weights = weights
        self.rng = random.Random(seed)
        self._setup_probabilities()

    def _setup_probabilities(self) -> None:
        """Настроить вероятности выбора."""
        total_weight = sum(self.weights)
        if total_weight <= 0:
            raise ValueError("Сумма весов должна быть > 0")

        # Нормализуем веса
        self.normalized_weights = [w / total_weight for w in self.weights]

        # Создаем кумулятивные вероятности для быстрого выбора
        self.cumulative_probabilities = []
        cumulative = 0.0
        for weight in self.normalized_weights:
            cumulative += weight
            self.cumulative_probabilities.append(cumulative)

    def select(self) -> int:
        """Выбрать случайную трансформацию по весам.

        Returns:
            int: индекс выбранной трансформации

        """
        r = self.rng.random()

        # Используем bisect для бинарного поиска
        return bisect.bisect_right(self.cumulative_probabilities, r)

    def get_weights(self) -> list[float]:
        """Получить веса трансформаций.

        Returns:
            List[float]: список весов

        """
        return self.weights.copy()
