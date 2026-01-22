# src/infrastructure/color_providers/factory.py
"""Фабрика провайдеров цветов.
"""


from src.core.exceptions import InvalidTransformationConfigError
from src.core.interfaces.color_provider import IColorProvider
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


class ColorProviderFactory:
    """Фабрика для создания провайдеров цветов.
    """

    # Реестр доступных провайдеров
    _registry: dict[str, type[IColorProvider]] = {}
    _initialized = False

    def __init__(self) -> None:
        """Инициализация фабрики."""
        if not self._initialized:
            self._initialize_registry()

    @classmethod
    def _initialize_registry(cls) -> None:
        """Инициализировать реестр провайдеров."""
        if cls._initialized:
            return

        from src.infrastructure.color_providers.basic_color_provider import (
            BasicColorProvider,
        )
        from src.infrastructure.color_providers.rainbow_color_provider import (
            RainbowColorProvider,
        )

        cls.register("basic", BasicColorProvider)
        cls.register("rainbow", RainbowColorProvider)

        cls._initialized = True

    @classmethod
    def register(cls, name: str, provider_class: type[IColorProvider]) -> None:
        """Зарегистрировать класс провайдера.

        Args:
            name: имя провайдера
            provider_class: класс провайдера

        """
        name = name.lower()

        if name in cls._registry:
            logger.warning(f"Провайдер '{name}' уже зарегистрирован")

        cls._registry[name] = provider_class

    def create(self, provider_type: str = "basic", **kwargs) -> IColorProvider:
        """Создать провайдер цветов.

        Args:
            provider_type: тип провайдера
            **kwargs: аргументы для конструктора провайдера

        Returns:
            IColorProvider: созданный провайдер

        Raises:
            InvalidTransformationConfigError: если провайдер не найден

        """
        provider_type = provider_type.lower()

        if provider_type not in self._registry:
            available = ", ".join(sorted(self._registry.keys()))
            raise InvalidTransformationConfigError(
                f"Провайдер '{provider_type}' не найден. " f"Доступные: {available}"
            )

        try:
            provider_class = self._registry[provider_type]

            return provider_class(**kwargs)


        except Exception as e:
            raise InvalidTransformationConfigError(
                f"Не удалось создать провайдер '{provider_type}': {e!s}"
            ) from e

    def get_available_providers(self) -> list[str]:
        """Получить список доступных провайдеров.

        Returns:
            list[str]: список имён провайдеров

        """
        return sorted(self._registry.keys())
