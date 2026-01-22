#!/usr/bin/env python3
"""Главный модуль - точка входа.
"""
import sys
import traceback

# Импортируем SOLID-сервис
from src.application.services.fractal_generator_service import (
    SolidFractalGeneratorService,
)
from src.core.exceptions import InvalidRenderConfigError, RenderingError
from src.core.models.render_config import RenderConfig
from src.infrastructure.color_providers.factory import ColorProviderFactory

# Импортируем конфигурационные утилиты
from src.infrastructure.config.config_loader import ConfigLoader
from src.infrastructure.engines.factories.engine_factory import EngineFactory
from src.infrastructure.renderers.factories.png_renderer_factory import (
    PNGRendererFactory,
)
from src.infrastructure.renderers.factories.render_buffer_factory import (
    RenderBufferFactory,
)

# Импортируем стратегии
from src.infrastructure.strategies.smart_engine_strategy import SmartEngineStrategy
from src.infrastructure.strategies.thread_aware_buffer_strategy import (
    ThreadAwareBufferStrategy,
)

# Импортируем фабрики
from src.infrastructure.transformations.factory import TransformationFactory
from src.shared.logging_config import get_logger, setup_logging

logger = get_logger(__name__)


def create_solid_service(config: RenderConfig) -> SolidFractalGeneratorService:
    """Создать SOLID-совместимый сервис со всеми зависимостями.

    Args:
        config: Объект RenderConfig, содержащий настройки, включая threads.

    Returns:
        SolidFractalGeneratorService: собранный сервис

    """
    # 1. Создаем фабрики
    transformation_factory = TransformationFactory()
    render_buffer_factory = RenderBufferFactory()

    # ИЗМЕНЕНИЕ 2: Передаем config в EngineFactory.
    # Это устраняет ошибку TypeError и позволяет EngineFactory
    # передать настройку MultiProcessEngineFactory.
    engine_factory = EngineFactory(render_config=config)

    color_provider_factory = ColorProviderFactory()
    png_renderer_factory = PNGRendererFactory()

    # 2. Создаем стратегии
    engine_strategy = SmartEngineStrategy()
    buffer_strategy = ThreadAwareBufferStrategy()

    # 4. Создаем валидатор
    from src.core.validators.render_config_validator import RenderConfigValidator

    config_validator = RenderConfigValidator(transformation_factory)

    # 5. Создаем координатор
    from src.infrastructure.coordinators.transformation_coordinator import (
        TransformationCoordinator,
    )

    transformation_coordinator = TransformationCoordinator(transformation_factory)

    # 6. Собираем SOLID-сервис
    return SolidFractalGeneratorService(
        # Фабрики
        render_buffer_factory=render_buffer_factory,
        engine_factory=engine_factory,
        color_provider_factory=color_provider_factory,
        png_renderer_factory=png_renderer_factory,
        transformation_factory=transformation_factory,
        # Стратегии
        engine_strategy=engine_strategy,
        buffer_strategy=buffer_strategy,
        # Сервисы
        config_validator=config_validator,
        # Координатор
        transformation_coordinator=transformation_coordinator,
    )


def main() -> None:
    """Главная функция приложения."""
    try:
        # Настройка логирования
        setup_logging(level=20)

        # Загрузка конфигурации
        config_loader = ConfigLoader()
        config = config_loader.load_config()

        # Создание сервиса
        # ИЗМЕНЕНИЕ 3: Передаем загруженный config в create_solid_service
        service = create_solid_service(config)

        # Валидация конфигурации
        if not service.validate_configuration(config):
            logger.error("Конфигурация невалидна.")
            sys.exit(1)

        # Генерация фрактала
        service.generate_fractal(config)

    except KeyboardInterrupt:
        logger.info("\nГенерация прервана пользователем")
        sys.exit(0)
    except InvalidRenderConfigError as e:
        logger.error(f"Ошибка конфигурации: {e}")
        sys.exit(1)
    except RenderingError as e:
        logger.error(f"Ошибка рендеринга: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Неожиданная ошибка: {e}")
        logger.debug(traceback.format_exc())
        sys.exit(1)


if __name__ == "__main__":
    main()
