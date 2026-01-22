# src/infrastructure/affine_transformers/affine_transformer.py
"""Реализация аффинного преобразования.
"""
import random

from src.core.factories.affine_params_factory import AffineParamsFactory
from src.core.factories.point_factory import PointFactory
from src.core.interfaces.affine_transformer import IAffineTransformer
from src.core.models.affine_params import AffineParams
from src.core.models.point import Point
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


class AffineTransformer(IAffineTransformer):
    """Реализация аффинного преобразования."""

    def __init__(self, params: AffineParams) -> None:
        """Инициализировать преобразование.

        Args:
            params: параметры аффинного преобразования

        """
        self.params = params
        logger.debug(f"Создан AffineTransformer: {params}")

    def transform(self, point: Point) -> Point:
        """Применить аффинное преобразование к точке.

        Формула:
            x' = a*x + b*y + c
            y' = d*x + e*y + f

        Args:
            point: исходная точка

        Returns:
            Point: преобразованная точка

        """
        x = point.x
        y = point.y

        # Применяем аффинное преобразование
        new_x = self.params.a * x + self.params.b * y + self.params.c
        new_y = self.params.d * x + self.params.e * y + self.params.f

        return PointFactory.create(new_x, new_y)

    @staticmethod
    def create_random_batch(
        rng: random.Random, count: int = 3
    ) -> list["AffineTransformer"]:
        """Создать несколько случайных преобразований.

        Args:
            rng: генератор случайных чисел
            count: количество преобразований

        Returns:
            List[AffineTransformer]: список преобразований

        """
        params_list = AffineParamsFactory.create_random_batch(rng, count)
        return [AffineTransformer(params) for params in params_list]

    def __str__(self) -> str:
        return f"AffineTransformer({self.params})"
