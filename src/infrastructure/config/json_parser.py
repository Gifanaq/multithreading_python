# src/infrastructure/config/json_parser.py
"""Парсер JSON конфигурационных файлов строго по ТЗ.
"""
import json
import os
from typing import Any

from src.core.exceptions import InvalidRenderConfigError
from src.core.factories.affine_params_factory import AffineParamsFactory
from src.core.factories.transformation_config_factory import TransformationConfigFactory
from src.core.interfaces.config_parser import IConfigParser
from src.core.models.affine_params import AffineParams
from src.core.models.render_config import RenderConfig
from src.core.models.transformation_config import TransformationConfig
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


class JSONParser(IConfigParser):
    """Парсер JSON конфигурационных файлов."""

    def parse(
        self, file_path: str
    ) -> RenderConfig:
        """Распарсить JSON файл конфигурации.

        Args:
            file_path: путь к JSON файлу
            existing_config: существующая конфигурация (не используется, но для интерфейса)

        Returns:
            RenderConfig: распарсенная конфигурация

        """
        try:
            # Проверяем файл
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Файл не найден: {file_path}")

            # Читаем JSON
            with open(file_path, encoding="utf-8") as f:
                data = json.load(f)

            logger.debug(f"Загружен JSON конфиг из {file_path}")

            # Парсим данные строго по структуре ТЗ
            width, height = self._parse_size(data.get("size", {}))
            iteration_count = data.get("iteration_count", 2500)
            output_path = data.get("output_path", "result.png")
            threads = data.get("threads", 1)
            seed = data.get("seed", 5.0)

            # Бонусные фичи
            gamma_correction = data.get("gamma_correction", False)
            gamma = data.get("gamma", 2.2)
            symmetry_level = data.get("symmetry_level", 1)

            # Преобразования
            functions_data = data.get("functions", [])
            functions = self._parse_functions(functions_data)

            # Аффинные параметры
            affine_params_data = data.get("affine_params", [])
            affine_params = self._parse_affine_params(affine_params_data)

            # Проверяем количество преобразований
            if len(functions) != len(affine_params) and affine_params:
                logger.warning(
                    f"Количество функций ({len(functions)}) не совпадает с "
                    f"количеством аффинных параметров ({len(affine_params)})"
                )

            # Создаем конфигурацию
            config = RenderConfig(
                width=width,
                height=height,
                seed=seed,
                iteration_count=iteration_count,
                output_path=output_path,
                threads=threads,
                affine_params=affine_params,
                functions=functions,
                gamma_correction=gamma_correction,
                gamma=gamma,
                symmetry_level=symmetry_level,
            )

            logger.info(f"Создана конфигурация из JSON: {config}")
            return config

        except json.JSONDecodeError as e:
            logger.error(f"Ошибка парсинга JSON: {e}")
            raise InvalidRenderConfigError(f"Некорректный JSON файл: {e!s}") from e
        except Exception as e:
            logger.error(f"Ошибка загрузки конфига из JSON: {e}", exc_info=True)
            raise InvalidRenderConfigError(
                f"Не удалось загрузить конфиг: {e!s}"
            ) from e

    def _parse_size(self, size_data: dict) -> tuple[int, int]:
        """Распарсить размеры из JSON."""
        width = size_data.get("width", 1920)
        height = size_data.get("height", 1080)
        return width, height

    def _parse_functions(
        self, functions_data: list[dict[str, Any]]
    ) -> list[TransformationConfig]:
        """Распарсить функции из JSON."""
        configs = []

        for i, item in enumerate(functions_data):
            try:
                name = item.get("name")
                if not name:
                    raise ValueError(f"Функция {i}: отсутствует имя")

                weight = item.get("weight", 1.0)
                params = item.get("params")

                config = TransformationConfigFactory.create(
                    name=name, weight=weight, params=params
                )
                configs.append(config)

            except Exception as e:
                raise ValueError(f"Ошибка в функции {i}: {e}")

        if not configs:
            raise ValueError("Не указано ни одной функции трансформации")

        logger.debug(f"Распарсено {len(configs)} функций трансформации из JSON")
        return configs

    def _parse_affine_params(
        self, affine_data: list[dict[str, float]]
    ) -> list[AffineParams]:
        """Распарсить аффинные параметры из JSON."""
        params_list = []

        for i, item in enumerate(affine_data):
            try:
                params = AffineParamsFactory.create(
                    a=item.get("a", 1.0),
                    b=item.get("b", 0.0),
                    c=item.get("c", 0.0),
                    d=item.get("d", 0.0),
                    e=item.get("e", 1.0),
                    f=item.get("f", 0.0),
                )
                params_list.append(params)

            except Exception as e:
                raise ValueError(f"Ошибка в аффинных параметрах {i}: {e}")

        logger.debug(
            f"Распарсено {len(params_list)} наборов аффинных параметров из JSON"
        )
        return params_list
