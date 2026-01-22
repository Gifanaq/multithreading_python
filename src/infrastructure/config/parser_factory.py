# src/infrastructure/config/parser_factory.py
"""Фабрика для создания парсеров конфигурации.
"""
from src.infrastructure.config.cli_parser import CLIParser
from src.infrastructure.config.config_loader import ConfigLoader
from src.infrastructure.config.json_parser import JSONParser
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


class ParserFactory:
    """Фабрика для создания парсеров конфигурации."""

    @staticmethod
    def create_cli_parser() -> CLIParser:
        """Создать CLI парсер."""
        return CLIParser()

    @staticmethod
    def create_json_parser() -> JSONParser:
        """Создать JSON парсер."""
        logger.debug("Создание JSON парсера")
        return JSONParser()

    @staticmethod
    def create_config_loader() -> ConfigLoader:
        """Создать загрузчик конфигурации с учетом приоритетов."""
        return ConfigLoader()
