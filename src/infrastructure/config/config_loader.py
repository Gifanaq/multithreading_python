# src/infrastructure/config/config_loader.py
"""Загрузчик конфигурации с учетом приоритетов: CLI > JSON > Default.
"""

from src.core.exceptions import InvalidRenderConfigError
from src.core.models.render_config import RenderConfig
from src.infrastructure.config.cli_parser import CLIParser
from src.infrastructure.config.json_parser import JSONParser
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


class ConfigLoader:
    """Загрузчик конфигурации с приоритетами."""

    def __init__(
        self,
        cli_parser: CLIParser | None = None,
        json_parser: JSONParser | None = None,
    ) -> None:
        """Инициализировать загрузчик.

        Args:
            cli_parser: парсер CLI
            json_parser: парсер JSON

        """
        self.cli_parser = cli_parser or CLIParser()
        self.json_parser = json_parser or JSONParser()

    def load_config(self) -> RenderConfig:
        """Загрузить конфигурацию с учетом приоритетов.

        Returns:
            RenderConfig: финальная конфигурация

        Raises:
            InvalidRenderConfigError: если конфигурация некорректна

        """
        try:
            logger.info("Загрузка конфигурации...")

            # 1. Парсим CLI аргументы
            cli_args = self.cli_parser.parser.parse_known_args()[0]

            # 2. Если указан JSON файл, загружаем его
            json_config = None
            if cli_args.config:
                json_config = self.json_parser.parse(cli_args.config)

            # 3. Объединяем с CLI (CLI имеет приоритет)


            return self.cli_parser.parse(existing_config=json_config)

        except Exception as e:
            logger.error(f"Ошибка загрузки конфигурации: {e}", exc_info=True)
            raise InvalidRenderConfigError(
                f"Не удалось загрузить конфигурацию: {e!s}"
            ) from e
