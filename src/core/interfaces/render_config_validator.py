# src/infrastructure/validators/render_config_validator.py
from src.core.interfaces.config_validator import IConfigValidator
from src.core.models.render_config import RenderConfig


class IRenderConfigValidator(IConfigValidator):
    """Валидатор конфигурации рендеринга."""

    def __init__(self, transformation_factory) -> None:
        """Инициализация."""
        self.transformation_factory = transformation_factory

    def validate(self, config: RenderConfig) -> bool:
        """Валидация."""
        # Вся логика валидации здесь
