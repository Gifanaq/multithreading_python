# src/infrastructure/image_processors/pipeline_factory.py
"""Фабрика для создания конвейеров обработки изображений.
"""

from src.core.exceptions import InvalidGammaError, InvalidSymmetryError
from src.core.models.render_settings import RenderSettings
from src.infrastructure.image_processors.gamma_processor import GammaProcessor
from src.infrastructure.image_processors.log_density_processor import (
    LogDensityProcessor,
)
from src.infrastructure.image_processors.processing_pipeline import ProcessingPipeline
from src.infrastructure.image_processors.symmetry_processor import SymmetryProcessor


class PipelineFactory:
    """Фабрика для создания конвейеров обработки изображений."""

    @staticmethod
    def create_pipeline(settings: RenderSettings) -> ProcessingPipeline:
        """Создать конвейер обработки на основе настроек.

        Args:
            settings: настройки рендеринга

        Returns:
            ProcessingPipeline: настроенный конвейер

        Raises:
            InvalidGammaError: если гамма некорректна
            InvalidSymmetryError: если уровень симметрии некорректен

        """
        pipeline = ProcessingPipeline()

        # 1. Всегда применяем логарифмическую плотность
        pipeline.add_processor(LogDensityProcessor())

        # 2. Применяем симметрию если нужно
        if settings.symmetry_level > 1:
            try:
                symmetry_processor = SymmetryProcessor(settings.symmetry_level)
                pipeline.add_processor(symmetry_processor)
            except ValueError as e:
                raise InvalidSymmetryError(str(e)) from e

        # 3. Применяем гамма-коррекцию если включена
        if settings.gamma_correction_enabled and settings.gamma is not None:
            try:
                gamma_processor = GammaProcessor(
                    gamma=settings.gamma, vibrancy=settings.vibrancy
                )
                pipeline.add_processor(gamma_processor)
            except ValueError as e:
                raise InvalidGammaError(str(e)) from e

        return pipeline
