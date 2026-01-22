# src/infrastructure/config/cli_parser.py
"""Парсер аргументов командной строки строго по ТЗ.
"""
import argparse

from src.core.exceptions import InvalidRenderConfigError
from src.core.factories.affine_params_factory import AffineParamsFactory
from src.core.factories.transformation_config_factory import TransformationConfigFactory
from src.core.interfaces.config_parser import IConfigParser
from src.core.models.affine_params import AffineParams
from src.core.models.render_config import RenderConfig
from src.core.models.transformation_config import TransformationConfig
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


class CLIParser(IConfigParser):
    """Парсер аргументов командной строки."""

    def __init__(self) -> None:
        """Инициализировать парсер."""
        self.parser = self._create_parser()

    def _create_parser(self) -> argparse.ArgumentParser:
        """Создать парсер аргументов строго по ТЗ."""
        parser = argparse.ArgumentParser(
            description="Генератор фрактальных пламен на основе Chaos Game",
            add_help=False,
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Примеры использования (из ТЗ):
  python main.py --seed 32.123531 -i 5000 -f swirl:1.0,horseshoe:0.8 -t 2
  python main.py --config config.json

Формат affine-params: a1,b1,c1,d1,e1,f1/a2,b2,c2,d2,e2,f2
Формат functions: name1:weight1,name2:weight2
            """,
        )

        # === ОСНОВНЫЕ ПАРАМЕТРЫ (из ТЗ) ===

        # Размер изображения
        size_group = parser.add_argument_group("Размер изображения")
        size_group.add_argument(
            "-w",
            "--width",
            type=int,
            default=None,
            help="Ширина итогового изображения (по умолчанию: 1920)",
        )
        size_group.add_argument(
            "-h",
            "--height",
            type=int,
            default=None,
            help="Высота итогового изображения (по умолчанию: 1080)",
        )

        # Параметры генерации
        gen_group = parser.add_argument_group("Параметры генерации")
        gen_group.add_argument(
            "--seed",
            type=float,
            default=None,
            help="Начальное значение генератора (по умолчанию: 5.0)",
        )
        gen_group.add_argument(
            "-i",
            "--iteration-count",
            type=int,
            default=None,
            help="Количество итераций генерации (по умолчанию: 2500)",
        )
        gen_group.add_argument(
            "-o",
            "--output-path",
            type=str,
            default=None,
            help="Путь для сохранения изображения в формате PNG (по умолчанию: result.png)",
        )
        gen_group.add_argument(
            "-t",
            "--threads",
            type=int,
            default=None,
            help="Количество потоков (по умолчанию: 1)",
        )

        # Преобразования
        transform_group = parser.add_argument_group("Преобразования")
        transform_group.add_argument(
            "-ap",
            "--affine-params",
            type=str,
            default=None,
            help="Конфигурация аффинных преобразований: a1,b1,c1,d1,e1,f1/a2,b2,c2,d2,e2,f2",
        )
        transform_group.add_argument(
            "-f",
            "--functions",
            type=str,
            default=None,
            help="Конфигурация трансформаций: имя:вес,имя:вес (например: swirl:1.0,horseshoe:0.8)",
        )

        # Конфигурационный файл
        config_group = parser.add_argument_group("Конфигурационный файл")
        config_group.add_argument(
            "--config",
            type=str,
            default=None,
            help="Относительный путь до файла конфигурации (необязательный)",
        )

        # === БОНУСНЫЕ ФИЧИ (из ТЗ) ===
        bonus_group = parser.add_argument_group("Бонусные функции")
        bonus_group.add_argument(
            "-g",
            "--gamma-correction",
            action="store_true",
            default=None,
            help="Включить гамма-коррекцию (бонусная функция)",
        )
        bonus_group.add_argument(
            "--gamma",
            type=float,
            default=None,
            help="Значение гаммы для коррекции (по умолчанию: 2.2, бонусная функция)",
        )
        bonus_group.add_argument(
            "-s",
            "--symmetry-level",
            type=int,
            default=None,
            help="Уровень симметрии N >= 1 (по умолчанию: 1, бонусная функция)",
        )

        # === ДОПОЛНИТЕЛЬНЫЕ ПАРАМЕТРЫ ===
        debug_group = parser.add_argument_group("Отладка")
        debug_group.add_argument(
            "--debug",
            action="store_true",
            default=False,
            help="Включить debug логирование",
        )
        debug_group.add_argument(
            "--log-file", type=str, default=None, help="Путь к файлу логов"
        )

        return parser

    def _get_base_config(self, existing_config: RenderConfig | None) -> dict:
        """Получить базовую конфигурацию (JSON или дефолты)."""
        if existing_config:
            return {
                "width": existing_config.width,
                "height": existing_config.height,
                "seed": existing_config.seed,
                "iteration_count": existing_config.iteration_count,
                "output_path": existing_config.output_path,
                "threads": existing_config.threads,
                "affine_params": existing_config.affine_params,
                "functions": existing_config.functions,
                "gamma_correction": existing_config.gamma_correction,
                "gamma": existing_config.gamma,
                "symmetry_level": existing_config.symmetry_level,
            }
        # Иначе используем дефолтные значения
        return {
            "width": 1920,
            "height": 1080,
            "seed": 5.0,
            "iteration_count": 2500,
            "output_path": "result.png",
            "threads": 1,
            # Дефолтные значения для списков
            "affine_params": [],
            "functions": None,  # None, так как это обязательный параметр
            "gamma_correction": False,
            "gamma": 2.2,
            "symmetry_level": 1,
        }

    def _update_from_cli(self, config_data: dict, parsed_args) -> dict:
        """Обновить конфигурацию из CLI аргументов."""
        if parsed_args.width is not None:
            config_data["width"] = parsed_args.width
        if parsed_args.height is not None:
            config_data["height"] = parsed_args.height
        if parsed_args.seed is not None:
            config_data["seed"] = parsed_args.seed
        if parsed_args.iteration_count is not None:
            config_data["iteration_count"] = parsed_args.iteration_count
        if parsed_args.output_path is not None:
            config_data["output_path"] = parsed_args.output_path
        if parsed_args.threads is not None:
            config_data["threads"] = parsed_args.threads

        # Бонусные фичи
        if parsed_args.gamma_correction is not None:
            config_data["gamma_correction"] = parsed_args.gamma_correction
        if parsed_args.gamma is not None:
            config_data["gamma"] = parsed_args.gamma
        if parsed_args.symmetry_level is not None:
            config_data["symmetry_level"] = parsed_args.symmetry_level

        return config_data

    def _validate_required_params(self, config_data: dict, parsed_args) -> None:
        """Проверить обязательные параметры."""
        # Проверяем, указаны ли функции:
        # 1. Либо явно в CLI (через parsed_args.functions)
        # 2. Либо уже есть в объединенной конфигурации (config_data['functions'])

        has_functions_in_config = (
            config_data.get("functions") is not None
            and len(config_data.get("functions", [])) > 0
        )

        # Если функции не были указаны в CLI И их нет в JSON/Дефолте
        if parsed_args.functions is None and not has_functions_in_config:
            raise ValueError(
                "Обязательный параметр -f/--functions не указан. "
                "Укажите функции трансформации в формате: имя:вес,имя:вес"
            )

        # Дополнительная валидация (например, потоки >= 1, итерации > 0)
        if config_data["threads"] < 1:
            raise ValueError("Количество потоков (-t/--threads) должно быть >= 1.")
        if config_data["iteration_count"] <= 0:
            raise ValueError(
                "Количество итераций (-i/--iteration-count) должно быть > 0."
            )

    def parse(
        self,
        source: list[str] | None = None,
        existing_config: RenderConfig | None = None,
    ) -> RenderConfig:
        """Распарсить аргументы командной строки.
        """
        try:
            # Парсим все аргументы CLI
            parsed_args = self.parser.parse_args(source)

            # 1. Начинаем с существующей конфигурации (JSON) или дефолтов
            config_data = self._get_base_config(existing_config)

            # 2. Обновляем основные параметры (threads, seed и т.д.) из CLI

            config_data = self._update_from_cli(config_data, parsed_args)

            # 3. Обновляем списки преобразований (CLI имеет высший приоритет)
            if parsed_args.functions is not None:
                config_data["functions"] = self._parse_functions(parsed_args.functions)

            if parsed_args.affine_params is not None:
                config_data["affine_params"] = self._parse_affine_params(
                    parsed_args.affine_params
                )

            self._validate_required_params(config_data, parsed_args)

            # 5. Создаем финальную конфигурацию


            return RenderConfig(
                width=config_data["width"],
                height=config_data["height"],
                seed=config_data["seed"],
                iteration_count=config_data["iteration_count"],
                output_path=config_data["output_path"],
                threads=config_data["threads"],
                affine_params=config_data["affine_params"],
                functions=config_data["functions"],
                gamma_correction=config_data["gamma_correction"],
                gamma=config_data["gamma"],
                symmetry_level=config_data["symmetry_level"],
            )

        except Exception as e:

            logger.error(f"Ошибка парсинга CLI аргументов: {e}", exc_info=True)
            self.parser.print_help()
            raise InvalidRenderConfigError(f"Неверные аргументы CLI: {e!s}") from e

    def _parse_affine_params(self, affine_str: str) -> list[AffineParams]:
        """Распарсить строку аффинных параметров."""
        if not affine_str or affine_str.strip() == "":
            return []

        params_list = []
        try:
            param_sets = affine_str.split("/")

            for i, param_set in enumerate(param_sets):
                values = param_set.split(",")
                if len(values) != 6:
                    raise ValueError(
                        f"Набор {i}: нужно 6 значений (a,b,c,d,e,f), "
                        f"получено {len(values)}"
                    )

                a, b, c, d, e, f = map(float, values)
                params = AffineParamsFactory.create(a, b, c, d, e, f)
                params_list.append(params)

            return params_list

        except Exception as e:
            raise ValueError(f"Неверный формат аффинных параметров: {e}")

    def _parse_functions(self, functions_str: str) -> list[TransformationConfig]:
        """Распарсить строку функций трансформации."""
        if not functions_str or functions_str.strip() == "":
            raise ValueError("Строка функций не может быть пустой")

        configs = []
        try:
            function_parts = functions_str.split(",")

            for i, part in enumerate(function_parts):
                part = part.strip()
                if not part:
                    continue

                if ":" in part:
                    name, weight_str = part.split(":", 1)
                    name = name.strip()
                    weight = float(weight_str.strip())
                else:
                    name = part.strip()
                    weight = 1.0

                config = TransformationConfigFactory.create(name=name, weight=weight)
                configs.append(config)

            if not configs:
                raise ValueError("Не указано ни одной функции трансформации")

            return configs

        except Exception as e:
            raise ValueError(f"Неверный формат функций: {e}")
