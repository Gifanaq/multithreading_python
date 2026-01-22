# src/core/validators/engine_config_validator.py
"""Валидатор конфигурации для движка Chaos Game.
"""

from src.core.interfaces.affine_transformer import IAffineTransformer
from src.core.interfaces.transformation import ITransformation


class EngineConfigValidator:
    """Валидатор конфигурации движка."""

    @staticmethod
    def validate(
        affine_transformers: list[IAffineTransformer],
        transformations: list[ITransformation],
        weights: list[float],
    ) -> None:
        """Валидировать конфигурацию движка.

        Args:
            affine_transformers: список аффинных преобразований
            transformations: список трансформаций
            weights: список весов

        Raises:
            ValueError: если конфигурация некорректна

        """
        # Проверка согласованности длин
        n_transformers = len(affine_transformers)
        n_transformations = len(transformations)
        n_weights = len(weights)

        if n_transformers != n_transformations:
            raise ValueError(
                f"Количество аффинных преобразований ({n_transformers}) "
                f"не совпадает с количеством трансформаций ({n_transformations})"
            )

        if n_weights != n_transformers:
            raise ValueError(
                f"Количество весов ({n_weights}) "
                f"не совпадает с количеством преобразований ({n_transformers})"
            )

        # Проверка весов
        total_weight = sum(weights)
        if total_weight <= 0:
            raise ValueError("Сумма весов должна быть > 0")

        # Проверка каждого веса
        for i, weight in enumerate(weights):
            if weight <= 0:
                raise ValueError(f"Вес {i} должен быть > 0, получен {weight}")
