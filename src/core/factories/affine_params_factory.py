# src/core/factories/affine_params_factory.py
"""Фабрика аффинных параметров."""
import random

from src.core.models.affine_params import AffineParams
from src.core.validators.affine_params_validator import AffineParamsValidator


class AffineParamsFactory:
    """Фабрика для создания аффинных параметров."""

    @staticmethod
    def create(
        a:  float,
        b: float,
        c:  float,
        d:  float,
        e:  float,
        f:  float,
    ) -> AffineParams:
        """Создать аффинные параметры.

        Returns:
            AffineParams: созданные параметры

        Raises:
            InvalidAffineParamsError: если параметры некорректны

        """
        params = AffineParams(
            a=float(a), b=float(b), c=float(c), d=float(d), e=float(e), f=float(f)
        )
        AffineParamsValidator.validate(params)
        return params

    @staticmethod
    def create_identity() -> AffineParams:
        """Создать единичное аффинное преобразование.

        Returns:
            AffineParams: единичная матрица

        """
        return AffineParamsFactory.create(1.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    @staticmethod
    def create_random(rng: random.Random) -> AffineParams:
        """Создает рандомный афин."""
        return AffineParamsFactory.create(
            a=rng.uniform(-1, 1),
            b=rng.uniform(-1, 1),
            c=rng.uniform(-2, 2),
            d=rng.uniform(-1, 1),
            e=rng.uniform(-1, 1),
            f=rng.uniform(-2, 2),
        )

    @staticmethod
    def create_random_batch(rng: random.Random, count: int = 3) -> list[AffineParams]:
        """Создать несколько случайных наборов параметров.

        Args:
            rng: генератор случайных чисел
            count: количество наборов

        Returns:
            List[AffineParams]: список параметров

        """
        return [AffineParamsFactory.create_random(rng) for _ in range(count)]
