# src/infrastructure/coordinators/transformation_coordinator.py
"""Координатор преобразований (вынесенная ответственность).
"""
import random

from src.core.factories.affine_params_factory import AffineParamsFactory
from src.core.models.render_config import RenderConfig
from src.infrastructure.affine_transformers.affine_transformer import AffineTransformer


class TransformationCoordinator:
    """Координатор для подготовки преобразований."""

    def __init__(self, transformation_factory) -> None:
        self.transformation_factory = transformation_factory

    def prepare_transformations(
        self, config: RenderConfig
    ) -> tuple[list[AffineTransformer], list, list[float]]:
        """Подготовить преобразования.

        Returns:
            Tuple: (affine_transformers, transformations, weights)

        """
        affine_transformers = []
        transformations = []
        weights = []

        # 1. Получаем аффинные параметры (или создаем если нет)
        if not config.affine_params:
            rng = random.Random(config.seed)
            # СОЗДАЕМ локальную переменную, НЕ изменяем config!
            affine_params = AffineParamsFactory.create_random_batch(
                rng, len(config.functions)
            )
        else:
            # Используем существующие параметры из config
            affine_params = config.affine_params  # ← это ссылка, НЕ изменение

        # 2. Создаем преобразования (используем локальную переменную affine_params)
        num_pairs = min(len(config.functions), len(affine_params))

        for i in range(num_pairs):
            func_config = config.functions[i]
            # Используем affine_params (локальная переменная), а не config.affine_params
            affine_param = affine_params[i]

            # Создаем преобразования
            affine_transformer = AffineTransformer(affine_param)
            transformation = self.transformation_factory.create(func_config)

            affine_transformers.append(affine_transformer)
            transformations.append(transformation)
            weights.append(func_config.weight)

        return affine_transformers, transformations, weights
