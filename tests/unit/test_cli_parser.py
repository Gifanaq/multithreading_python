
from typing import TYPE_CHECKING

import pytest

from src.core.exceptions import InvalidRenderConfigError
from src.core.models.affine_params import AffineParams
from src.core.models.transformation_config import TransformationConfig
from src.infrastructure.config.cli_parser import CLIParser

if TYPE_CHECKING:
    from src.core.models.render_config import RenderConfig

# === Вспомогательные функции для мокирования ===

def mock_trans_config_factory_create(name, weight):
    """Имитирует создание TransformationConfig для тестирования CLIParser."""
    return TransformationConfig(name=name, weight=weight)

def mock_affine_params_factory_create(a, b, c, d, e, f):
    """Имитирует создание AffineParams для тестирования CLIParser."""
    return AffineParams(a=a, b=b, c=c, d=d, e=e, f=f)

@pytest.fixture
def parser(monkeypatch):
    """Фикстура для CLIParser, мокирующая фабрики по умолчанию."""
    # Мокируем фабрики, чтобы они возвращали ожидаемые объекты,
    # и парсер мог создавать RenderConfig
    monkeypatch.setattr(
        "src.infrastructure.config.cli_parser.TransformationConfigFactory.create",
        mock_trans_config_factory_create
    )
    monkeypatch.setattr(
        "src.infrastructure.config.cli_parser.AffineParamsFactory.create",
        mock_affine_params_factory_create
    )
    return CLIParser()

# ==============================================================================
# 1. ТЕСТЫ ДЕФОЛТОВ И БАЗОВОГО ПАРСИНГА
# ==============================================================================

def test_cli_parser_parses_defaults_when_no_args_and_only_required_function_is_present(parser):
    """Тестирует, что парсер возвращает дефолтные значения при пустых аргументах."""
    # Запускаем парсер с аргументами только для обязательного параметра
    config: RenderConfig = parser.parse(source=["-f", "mock:1.0"])

    # Проверка обязательных дефолтов
    assert config.width == 1920
    assert config.height == 1080
    assert config.iteration_count == 2500
    assert config.output_path == "result.png"
    assert config.threads == 1
    assert config.seed == 5.0

    # Проверка дефолтов списков
    assert config.affine_params == []
    assert len(config.functions) == 1
    assert config.functions[0].name == "mock"


@pytest.mark.parametrize(
    "arg_name, arg_value, expected_config_attr, expected_value",
    [
        ("-w", "800", "width", 800),
        ("-h", "600", "height", 600),
        ("-i", "1000", "iteration_count", 1000),
        ("-o", "test.png", "output_path", "test.png"),
        ("-t", "4", "threads", 4),
        ("--seed", "123.45", "seed", 123.45),
        ("-g", None, "gamma_correction", True), # 'action="store_true"'
        ("--gamma", "3.3", "gamma", 3.3),
        ("-s", "4", "symmetry_level", 4),
    ],
)
def test_cli_parser_overrides_base_params_correctly(
    parser, arg_name, arg_value, expected_config_attr, expected_value
):
    """Тестирует, что CLI аргументы успешно переопределяют дефолты."""
    args = []
    if arg_value is not None:
        args.extend([arg_name, arg_value])
    else:
        args.append(arg_name)

    # Добавляем обязательную функцию
    args.extend(["-f", "test:1.0"])

    config: RenderConfig = parser.parse(source=args)

    assert getattr(config, expected_config_attr) == expected_value


# ==============================================================================
# 2. ТЕСТЫ ПРИОРИТЕТА CLI над JSON/EXISTING_CONFIG
# ==============================================================================

def test_cli_overrides_existing_config(parser, minimal_render_config):
    """Тестирует, что аргументы CLI переопределяют значения из existing_config (имитация JSON)."""
    # CLI аргументы, которые должны переопределить JSON
    cli_args = [
        "-w", "500",                   # JSON: 100 -> CLI: 500
        "--seed", "99.9",              # JSON: 1.1 -> CLI: 99.9
        "-t", "5",                     # JSON: 2 -> CLI: 5
        "-o", "cli_result.png",        # JSON: json_result.png -> CLI: cli_result.png
        "-g",                          # JSON: True -> CLI: True (но проверим, что не None)
        "--gamma", "1.8",              # JSON: 3.0 -> CLI: 1.8
        "-f", "new_func:0.5"           # JSON: [sinusoidal] -> CLI: [new_func]
    ]

    config: RenderConfig = parser.parse(source=cli_args, existing_config=minimal_render_config)

    assert config.width == 500
    assert config.seed == 99.9
    assert config.threads == 5
    assert config.output_path == "cli_result.png"
    assert config.gamma_correction is True
    assert config.gamma == 1.8

    # Функции должны быть переопределены CLI
    assert len(config.functions) == 1
    assert config.functions[0].name == "new_func"
    assert config.functions[0].weight == 0.5


def test_cli_does_not_override_existing_config_if_none_provided(parser, minimal_render_config):
    """Тестирует, что существующая конфигурация сохраняется, если CLI аргументы не предоставлены."""
    # Передаем пустые аргументы CLI.
    # Парсер должен найти функции в minimal_render_config и пройти валидацию.
    config: RenderConfig = parser.parse(source=[], existing_config=minimal_render_config)

    # Значения должны оставаться из existing_config
    assert config.width == 100
    assert config.seed == 1.1
    assert config.threads == 2
    assert config.gamma == 3.0
    assert len(config.functions) == 1
    assert config.functions[0].name == "sinusoidal" # Из minimal_render_config


# ==============================================================================
# 3. ТЕСТЫ ПАРСИНГА АФФИННЫХ ПАРАМЕТРОВ И ФУНКЦИЙ
# ==============================================================================

def test_parse_functions_with_and_without_weight(parser):
    """Тестирует парсинг строки функций с весами и без, используя мок-фикстуру."""
    functions_str = "swirl:1.0,polar:0.5,sin"
    configs = parser._parse_functions(functions_str)

    assert len(configs) == 3
    assert configs[0].name == "swirl"
    assert configs[0].weight == 1.0
    assert configs[1].name == "polar"
    assert configs[1].weight == 0.5
    assert configs[2].name == "sin"
    assert configs[2].weight == 1.0 # Дефолтный вес 1.0


def test_parse_affine_params_with_multiple_sets(parser):
    """Тестирует парсинг нескольких наборов аффинных параметров."""
    affine_str = "1,2,3,4,5,6/7,8,9,10,11,12"
    params = parser._parse_affine_params(affine_str)

    assert len(params) == 2
    assert params[0].a == 1
    assert params[1].a == 7
    # Проверяем, что мок-функция была вызвана корректно
    assert params[0].f == 6
    assert params[1].f == 12


def test_parse_affine_params_handles_empty_string(parser):
    """Тестирует, что пустая строка аффинных параметров возвращает пустой список."""
    assert parser._parse_affine_params("") == []
    assert parser._parse_affine_params("   ") == []


def test_parse_functions_handles_empty_string_raises(parser):
    """Тестирует, что пустая строка функций выбрасывает ошибку."""
    with pytest.raises(ValueError, match="Строка функций не может быть пустой"):
        parser._parse_functions("")


# ==============================================================================
# 4. ТЕСТЫ ВАЛИДАЦИИ И ОБРАБОТКИ ОШИБОК
# ==============================================================================

def test_validation_fails_when_functions_are_missing_in_all_sources(parser):
    """Тестирует, что парсер выбрасывает ошибку."""
    # Имитируем запуск без -f, а existing_config=None
    with pytest.raises(InvalidRenderConfigError,
                       match=r"Обязательный параметр -f/--functions не указан"):
        parser.parse(source=[])


@pytest.mark.parametrize(
    "arg_name, arg_value, expected_error_part",
    [
        ("-i", "0", "должно быть > 0"), # iteration_count <= 0
        ("-t", "0", "должно быть >= 1"), # threads < 1
    ],
)
def test_validation_fails_on_invalid_numeric_values(
    parser, arg_name, arg_value, expected_error_part
):
    """Тестирует, что парсер выбрасывает ошибку при невалидных числовых значениях."""
    args = [arg_name, arg_value, "-f", "test:1.0"]

    with pytest.raises(InvalidRenderConfigError, match=expected_error_part):
        parser.parse(source=args)


@pytest.mark.parametrize(
    "affine_str, expected_error_part",
    [
        ("1,2,3,4,5", "нужно 6 значений"),
        ("1,2,3,4,5,6/7,8,9,10,11", "нужно 6 значений"),
        ("1,2,3,4,5,abc", "Неверный формат аффинных параметров"),
    ],
)
def test_parse_affine_params_raises_on_invalid_format(parser, affine_str,
                                                      expected_error_part):
    """Тестирует обработку невалидного формата аффинных параметров."""
    with pytest.raises(ValueError, match=expected_error_part):
        parser._parse_affine_params(affine_str)



