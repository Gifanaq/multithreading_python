# src/core/factories/render_config_factory.py
"""Фабрика конфигураций рендеринга."""

from src.core.models.affine_params import AffineParams
from src.core.models.render_config import RenderConfig
from src.core.models.transformation_config import TransformationConfig
from src.core.validators.render_config_validator import RenderConfigValidator


class RenderConfigFactory:
    """Фабрика для создания конфигураций рендеринга."""

    @staticmethod
    def create_default() -> RenderConfig:
        """Создать конфигурацию по умолчанию.

        Returns:
            RenderConfig: конфигурация по умолчанию

        """
        return RenderConfigFactory.create(
            width=1920,
            height=1080,
            seed=5.0,
            iteration_count=2500,
            output_path="result.png",
            threads=1,
            affine_params=[],
            functions=[],
            gamma_correction=False,
            gamma=2.2,
            symmetry_level=1,
        )

    @staticmethod
    def create(
        width: int = 1920,
        height: int = 1080,
        seed: float = 5.0,
        iteration_count: int = 2500,
        output_path: str = "result.png",
        threads: int = 1,
        affine_params: list[AffineParams] | None = None,
        functions: list[TransformationConfig] | None = None,
        gamma_correction: bool = False,
        gamma: float = 2.2,
        symmetry_level: int = 1,
    ) -> RenderConfig:
        """Создать конфигурацию рендеринга.

        Args:
            width: ширина изображения
            height: высота изображения
            seed: seed для генератора случайных чисел
            iteration_count: количество итераций
            output_path: путь для сохранения
            threads: количество потоков
            affine_params: список аффинных параметров
            functions: список конфигураций трансформаций
            gamma_correction: применять гамма-коррекцию
            gamma: значение гаммы
            symmetry_level: уровень симметрии

        Returns:
            RenderConfig: созданная конфигурация

        Raises:
            InvalidRenderConfigError: если конфигурация некорректна

        """
        config = RenderConfig(
            width=width,
            height=height,
            seed=float(seed),
            iteration_count=iteration_count,
            output_path=output_path,
            threads=threads,
            affine_params=affine_params or [],
            functions=functions or [],
            gamma_correction=gamma_correction,
            gamma=float(gamma),
            symmetry_level=symmetry_level,
        )

        RenderConfigValidator.validate(config)
        return config
