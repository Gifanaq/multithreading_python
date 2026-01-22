# src/infrastructure/renderers/factories/png_renderer_factory.py
"""Фабрика для создания PNG рендереров.
"""

from src.core.interfaces.image_processor import IImageProcessor
from src.core.interfaces.image_renderer import IImageRenderer
from src.core.models.render_settings import RenderSettings
from src.infrastructure.image_processors.pipeline_factory import PipelineFactory
from src.infrastructure.renderers.png_renderer import PNGRenderer


class PNGRendererFactory:
    """Фабрика для создания PNG рендереров."""

    def __init__(self, pipeline_factory: PipelineFactory | None = None) -> None:
        """Инициализировать фабрику.

        Args:
            pipeline_factory: фабрика конвейеров обработки

        """
        self.pipeline_factory = pipeline_factory or PipelineFactory()

    def create(
        self,
        render_settings: RenderSettings | None = None,
        custom_processor: IImageProcessor | None = None,
    ) -> IImageRenderer:
        """Создать PNG рендерер.

        Args:
            render_settings: настройки рендеринга
            custom_processor: пользовательский обработчик изображений

        Returns:
            IImageRenderer: созданный PNG рендерер

        """
        image_processor = custom_processor

        # Если не передан кастомный процессор, создаем конвейер из настроек
        if image_processor is None and render_settings is not None:
            image_processor = self.pipeline_factory.create_pipeline(render_settings)


        return PNGRenderer(
            settings=render_settings or RenderSettings(),
            image_processor=image_processor,
        )

    def create_default(self) -> IImageRenderer:
        """Создать PNG рендерер с настройками по умолчанию.

        Returns:
            IImageRenderer: рендерер по умолчанию

        """
        default_settings = RenderSettings()
        return self.create(default_settings)
