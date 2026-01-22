# tests/conftest.py
"""Общие фикстуры для всех тестов."""
import json
import os
import tempfile

import pytest

from src.core.models.affine_params import AffineParams
from src.core.models.render_config import RenderConfig
from src.core.models.transformation_config import TransformationConfig
from src.infrastructure.transformations.factory import TransformationFactory


@pytest.fixture
def transformation_factory():
    """Фабрика трансформаций."""
    return TransformationFactory()


@pytest.fixture
def valid_render_config():
    """Валидная конфигурация рендеринга."""
    return RenderConfig(
        width=800,
        height=600,
        iteration_count=5000,
        output_path="test_output.png",
        threads=1,
        seed=42,
        functions=[
            TransformationConfig(name="swirl", weight=1.0),
            TransformationConfig(name="horseshoe", weight=0.8),
        ],
        affine_params=[
            AffineParams(0.5, 0.1, 0.0, -0.1, 0.5, 0.0),
            AffineParams(0.4, -0.2, 0.1, 0.2, 0.4, -0.1),
        ],
        gamma_correction=True,
        gamma=2.2,
        symmetry_level=2,
    )


@pytest.fixture
def temp_json_file():
    """Создает временный JSON файл."""
    config_data = {
        "size": {"width": 800, "height": 600},
        "iteration_count": 5000,
        "output_path": "test.png",
        "threads": 1,
        "seed": 42,
        "functions": [
            {"name": "swirl", "weight": 1.0},
            {"name": "horseshoe", "weight": 0.8},
        ],
        "affine_params": [
            {"a": 0.5, "b": 0.1, "c": 0.0, "d": -0.1, "e": 0.5, "f": 0.0}
        ],
        "gamma_correction": True,
        "gamma": 2.2,
        "symmetry_level": 2,
    }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(config_data, f)
        temp_file = f.name

    yield temp_file

    # Удаляем после теста
    if os.path.exists(temp_file):
        os.unlink(temp_file)


@pytest.fixture
def simple_buffer():
    """Простой буфер для тестов."""
    from src.infrastructure.renderers.render_buffer import RenderBuffer

    return RenderBuffer(width=100, height=100)


@pytest.fixture
def mock_affine_params_factory(mocker):
    """Мок AffineParamsFactory для изоляции CLIParser."""
    # Мокируем статичный метод .create()
    mock_factory = mocker.patch(
        "src.infrastructure.config.cli_parser.AffineParamsFactory"
    )
    # Гарантируем, что .create() возвращает объект AffineParams
    mock_factory.create.return_value = AffineParams(a=0.1, b=0.2, c=0.3, d=0.4, e=0.5, f=0.6)
    return mock_factory


@pytest.fixture
def mock_transformation_config_factory(mocker):
    """Мок TransformationConfigFactory для изоляции CLIParser."""
    # Мокируем статичный метод .create()
    mock_factory = mocker.patch(
        "src.infrastructure.config.cli_parser.TransformationConfigFactory"
    )
    # Гарантируем, что .create() возвращает объект TransformationConfig
    mock_factory.create.return_value = TransformationConfig(name="swirl", weight=1.0)
    return mock_factory


@pytest.fixture
def minimal_render_config():
    """Возвращает минимально необходимый RenderConfig (для проверки приоритетов)."""
    return RenderConfig(
        width=100,
        height=100,
        seed=1.1,
        iteration_count=10,
        output_path="json_result.png",
        threads=2,
        affine_params=[AffineParams(0.5, 0, 0, 0, 0.5, 0)],
        functions=[TransformationConfig("sinusoidal", 1.0)],
        gamma_correction=True,
        gamma=3.0,
        symmetry_level=5,
    )
