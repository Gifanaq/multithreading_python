# src/shared/logging_config.py
"""Конфигурация логирования проекта.
"""
import logging
import sys


def setup_logging(
    level: int = logging.INFO,
    log_file: str | None = None,
    enable_debug: bool = False,
) -> None:
    """Настроить логирование для проекта.

    Args:
        level: уровень логирования (logging.DEBUG, INFO, WARNING, ERROR)
        log_file: путь к файлу логов (опционально)
        enable_debug: включить DEBUG логи для нашего проекта

    """
    # Убираем все существующие handlers
    root_logger = logging.getLogger()
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    # Форматтер для логов
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Устанавливаем уровень для корневого логгера
    root_logger.setLevel(level)

    # Консольный handler (stdout для INFO, stderr для ERROR)
    class InfoFilter(logging.Filter):
        def filter(self, record: logging.LogRecord) -> bool:
            return record.levelno <= logging.INFO

    # Handler для INFO и ниже (в stdout)
    info_handler = logging.StreamHandler(sys.stdout)
    info_handler.setFormatter(formatter)
    info_handler.setLevel(level)
    info_handler.addFilter(InfoFilter())
    root_logger.addHandler(info_handler)

    # Handler для WARNING и выше (в stderr)
    error_handler = logging.StreamHandler(sys.stderr)
    error_handler.setFormatter(formatter)
    error_handler.setLevel(logging.WARNING)
    root_logger.addHandler(error_handler)

    # Файловый handler (если указан)
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        file_handler.setLevel(level)
        root_logger.addHandler(file_handler)

    # Настраиваем уровень для нашего проекта
    project_logger = logging.getLogger("src")
    if enable_debug:
        project_logger.setLevel(logging.DEBUG)
    else:
        project_logger.setLevel(logging.INFO)

    # Убираем логи от сторонних библиотек
    logging.getLogger("PIL").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """Получить логгер с правильным именем.

    Args:
        name: имя модуля (обычно __name__)

    Returns:
        logging.Logger: настроенный логгер

    """
    # Нормализуем имя логгера
    if name.startswith("src."):
        name = name[4:]  # Убираем префикс 'src.'
    elif "__main__" in name:
        name = "main"

    return logging.getLogger(name)
