# tests/unit/test_validation.py
"""Тесты валидации."""
import pytest

from src.core.models.render_config import RenderConfig
from src.core.models.transformation_config import TransformationConfig
from src.core.validators.render_config_validator import RenderConfigValidator


class TestRenderConfigValidator:
    """Тесты валидатора конфигурации."""

    @pytest.fixture
    def validator(self, transformation_factory):
        """Валидатор с фабрикой трансформаций."""
        return RenderConfigValidator(transformation_factory)

    def test_valid_config(self, validator, valid_render_config):
        """Тест валидной конфигурации."""
        assert validator.validate(valid_render_config) is True

    @pytest.mark.parametrize(
        "width,height,should_be_valid",
        [
            (800, 600, True),
            (0, 600, False),  # Нулевая ширина
            (800, 0, False),  # Нулевая высота
            (-100, 600, False),  # Отрицательная ширина
            (10001, 600, False),  # Слишком большая ширина
        ],
    )
    def test_dimension_validation(self, validator, width, height, should_be_valid):
        """Тест валидации размеров."""
        config = RenderConfig(
            width=width,
            height=height,
            iteration_count=5000,
            functions=[TransformationConfig(name="swirl", weight=1.0)],
        )

        assert validator.validate(config) == should_be_valid

    @pytest.mark.parametrize(
        "iteration_count,should_be_valid",
        [
            (1, True),
            (1000, True),
            (0, False),  # Ноль итераций
            (-100, False),  # Отрицательные итерации
            (10000001, False),  # Слишком много итераций
        ],
    )
    def test_iteration_validation(self, validator, iteration_count, should_be_valid):
        """Тест валидации количества итераций."""
        config = RenderConfig(
            width=800,
            height=600,
            iteration_count=iteration_count,
            functions=[TransformationConfig(name="swirl", weight=1.0)],
        )

        assert validator.validate(config) == should_be_valid

    @pytest.mark.parametrize(
        "threads,should_be_valid",
        [
            (1, True),
            (4, True),
            (0, False),  # Ноль потоков
            (-1, False),  # Отрицательные потоки
            (33, False),  # Слишком много потоков
        ],
    )
    def test_thread_validation(self, validator, threads, should_be_valid):
        """Тест валидации количества потоков."""
        config = RenderConfig(
            width=800,
            height=600,
            iteration_count=5000,
            threads=threads,
            functions=[TransformationConfig(name="swirl", weight=1.0)],
        )

        assert validator.validate(config) == should_be_valid

    @pytest.mark.parametrize(
        ("output_path","should_be_valid"),
        [
            ("test.png", True),
            ("/path/to/test.png", True),
            ("test.jpg", False),  # Не PNG
            ("", False),  # Пустая строка
            (None, False),  # None
        ],
    )
    def test_output_path_validation(self, validator, output_path, should_be_valid):
        """Тест валидации пути вывода."""
        config = RenderConfig(
            width=800,
            height=600,
            iteration_count=5000,
            output_path=output_path,
            functions=[TransformationConfig(name="swirl", weight=1.0)],
        )

        assert validator.validate(config) == should_be_valid

    def test_missing_functions_validation(self, validator):
        """Тест валидации отсутствия функций."""
        config = RenderConfig(
            width=800, height=600, iteration_count=5000, functions=[]  # Пустой список!
        )

        assert validator.validate(config) is False

    def test_invalid_transformation_validation(self, validator):
        """Тест валидации несуществующей трансформации."""
        config = RenderConfig(
            width=800,
            height=600,
            iteration_count=5000,
            functions=[TransformationConfig(name="nonexistent", weight=1.0)],
        )

        assert validator.validate(config) is False

    @pytest.mark.parametrize(
        ("gamma","should_be_valid"),
        [
            (2.2, True),
            (1.0, True),
            (0.0, False),  # Ноль
            (-1.0, False),  # Отрицательная
            (float("inf"), False),  # Бесконечность
        ],
    )
    def test_gamma_validation(self, validator, gamma, should_be_valid):
        """Тест валидации гаммы."""
        config = RenderConfig(
            width=800,
            height=600,
            iteration_count=5000,
            gamma=gamma,
            functions=[TransformationConfig(name="swirl", weight=1.0)],
        )

        assert validator.validate(config) == should_be_valid

    @pytest.mark.parametrize(
        ("symmetry_level","should_be_valid"),
        [
            (1, True),
            (2, True),
            (10, True),
            (0, False),  # Ноль
            (-1, False),  # Отрицательная
        ],
    )
    def test_symmetry_validation(self, validator, symmetry_level, should_be_valid):
        """Тест валидации уровня симметрии."""
        config = RenderConfig(
            width=800,
            height=600,
            iteration_count=5000,
            symmetry_level=symmetry_level,
            functions=[TransformationConfig(name="swirl", weight=1.0)],
        )

        assert validator.validate(config) == should_be_valid
