
"""Фабрика трансформаций.
"""

from src.core.exceptions import InvalidTransformationConfigError
from src.core.interfaces.transformation import ITransformation
from src.core.models.transformation_config import TransformationConfig
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


class TransformationFactory:
    """Фабрика для создания трансформаций.
    """

    _registry: dict[str, type[ITransformation]] = {}
    _initialized = False

    def __init__(self) -> None:
        """Инициализация."""
        if not self._initialized:
            self._initialize_registry()

    @classmethod
    def _initialize_registry(cls) -> None:
        """Инициализировать реестр трансформаций."""
        if cls._initialized:
            return

        # Импорты (ленивые, чтобы избежать циклических зависимостей)
        from src.infrastructure.transformations.horsehoe import Horseshoe
        from src.infrastructure.transformations.polar import Polar  # НОВОЕ!
        from src.infrastructure.transformations.sinusoidal import Sinusoidal
        from src.infrastructure.transformations.spherical import Spherical
        from src.infrastructure.transformations.swirl import Swirl

        # Регистрация всех трансформаций
        cls.register("sinusoidal", Sinusoidal)
        cls.register("spherical", Spherical)
        cls.register("swirl", Swirl)
        cls.register("horseshoe", Horseshoe)
        cls.register("polar", Polar)

        cls._initialized = True

    @classmethod
    def register(cls, name: str, transformation_class: type[ITransformation]) -> None:
        """Зарегистрировать класс трансформации."""
        name = name.lower()

        if name in cls._registry:
            logger.warning(f"Трансформация '{name}' уже зарегистрирована")

        cls._registry[name] = transformation_class

    def create(self, config: TransformationConfig) -> ITransformation:
        """Создать трансформацию по конфигурации."""
        name = config.name.lower()

        if name not in self._registry:
            available = ", ".join(sorted(self._registry.keys()))
            raise InvalidTransformationConfigError(
                f"Трансформация '{name}' не найдена. Доступные: {available}"
            )

        try:
            transformation_class = self._registry[name]

            return transformation_class()

        except Exception as e:
            raise InvalidTransformationConfigError(
                f"Не удалось создать трансформацию '{name}': {e!s}"
            ) from e

    def get_available_transformations(self) -> list[str]:
        """Получить список доступных трансформаций."""
        return sorted(self._registry.keys())
