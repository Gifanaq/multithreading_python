# src/application/services/fractal_generator_service.py
"""SOLID-совместимый сервис генерации фракталов.
"""
import time

from src.core.exceptions import RenderingError
from src.core.interfaces.affine_transformer import IAffineTransformer
from src.core.interfaces.buffer_strategy import IBufferStrategy
from src.core.interfaces.config_validator import IConfigValidator
from src.core.interfaces.engine_strategy import IEngineStrategy
from src.core.interfaces.fractal_service import IFractalService
from src.core.models.render_config import RenderConfig
from src.core.models.render_settings import RenderSettings
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


class SolidFractalGeneratorService(IFractalService):
    """SOLID-совместимый сервис с единой ответственностью: координация.

    Все конкретные реализации вынесены в зависимости.
    """

    def __init__(
        self,
        # Фабрики
        render_buffer_factory,
        engine_factory,
        color_provider_factory,
        png_renderer_factory,
        transformation_factory,
        # Стратегии (внедряются через DI)
        engine_strategy: IEngineStrategy,
        buffer_strategy: IBufferStrategy,
        # Вспомогательные сервисы
        config_validator: IConfigValidator,
        # Координатор преобразований (вынесен в отдельный класс)
        transformation_coordinator=None,
    ) -> None:
        """Инициализировать SOLID-совместимый сервис.

        Note:
            Все зависимости внедряются через конструктор.
            Сервис НЕ создает конкретные реализации.

        """
        # Фабрики
        self.render_buffer_factory = render_buffer_factory
        self.engine_factory = engine_factory
        self.color_provider_factory = color_provider_factory
        self.png_renderer_factory = png_renderer_factory
        self.transformation_factory = transformation_factory

        # Стратегии
        self.engine_strategy = engine_strategy
        self.buffer_strategy = buffer_strategy

        # Сервисы
        self.config_validator = config_validator

        # Координатор
        self.transformation_coordinator = transformation_coordinator

    def generate_fractal(self, config: RenderConfig) -> None:
        """ЕДИНСТВЕННАЯ ответственность этого метода: координировать.
        """
        try:
            start_time = time.time()

            # 1. Валидация (делегируем валидатору)
            if not self.config_validator.validate(config):
                raise RenderingError("Конфигурация невалидна")

            # 2. Создание буфера (делегируем стратегии и фабрике)
            buffer_type = self.buffer_strategy.determine_buffer_type(config)
            buffer = self.render_buffer_factory.create(
                width=config.width, height=config.height, buffer_type=buffer_type
            )

            # 3. Подготовка преобразований (делегируем координатору)
            if self.transformation_coordinator:
                affine_transformers, transformations, weights = (
                    self.transformation_coordinator.prepare_transformations(config)
                )
            else:
                # Fallback (можно вынести в отдельный класс)
                affine_transformers, transformations, weights = (
                    self._prepare_transformations_fallback(config)
                )

            # 4. Создание провайдера цветов (делегируем фабрике)
            color_provider = self.color_provider_factory.create(
                "basic", seed=config.seed
            )

            # 5. Выбор и создание движка (делегируем стратегии и фабрике)
            engine_type = self.engine_strategy.determine_engine_type(config)
            engine = self.engine_factory.create_with_type(
                engine_type=engine_type,
                buffer=buffer,
                affine_transformers=affine_transformers,
                transformations=transformations,
                color_provider=color_provider,
                weights=weights,
                seed=config.seed,
            )

            # 6. Запуск Chaos Game
            engine.run(config.iteration_count)

            # 7. Создание и запуск рендерера (делегируем фабрике)
            renderer = self.png_renderer_factory.create(
                render_settings=self._create_render_settings(config)
            )
            renderer.render(buffer, config.output_path)

            # 8. Логирование статистики (делегируем логгеру)
            elapsed_time = time.time() - start_time

            logger.info(f"Генерация завершена за {elapsed_time:.2f} секунд")

        except Exception as e:
            logger.error(f"Ошибка генерации фрактала: {e}", exc_info=True)
            raise RenderingError(f"Не удалось сгенерировать фрактал: {e!s}") from e

    def _prepare_transformations_fallback(self, config) -> tuple[list[IAffineTransformer], list, list[float]]:
        """Fallback метод (должен быть вынесен в отдельный класс)."""
        # Простая реализация для обратной совместимости
        from src.infrastructure.coordinators.transformation_coordinator import (
            TransformationCoordinator,
        )

        coordinator = TransformationCoordinator(self.transformation_factory)
        return coordinator.prepare_transformations(config)

    def _create_render_settings(self, config) -> RenderSettings:
        """Создание настроек рендеринга (можно вынести)."""
        return RenderSettings(
            gamma=config.gamma if config.gamma_correction else None,
            vibrancy=0.5,
            symmetry_level=config.symmetry_level,
        )

    def validate_configuration(self, config: RenderConfig) -> bool:
        """Делегируем валидатору."""
        return self.config_validator.validate(config)

    def get_available_transformations(self) -> list:
        """Делегируем фабрике."""
        return self.transformation_factory.get_available_transformations()
