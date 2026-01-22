# src/core/validators/render_config_validator.py
"""Валидатор конфигурации рендеринга."""
import math
import os

from src.core.exceptions import InvalidRenderConfigError
from src.core.interfaces.render_config_validator import IRenderConfigValidator
from src.core.models.affine_params import AffineParams
from src.core.models.render_config import RenderConfig
from src.core.models.transformation_config import TransformationConfig
from src.core.validators.affine_params_validator import AffineParamsValidator
from src.core.validators.transformation_config_validator import (
    TransformationConfigValidator,
)


class RenderConfigValidator(IRenderConfigValidator):
    """Валидатор конфигурации рендеринга."""

    def __init__(self, transformation_factory) -> None:
        self.transformation_factory = transformation_factory

    def validate(self, config: RenderConfig) -> bool:
        """Валидировать конфигурацию рендеринга.

        Args:
            config: конфигурация для валидации

        Returns:
            bool: True если конфигурация валидна

        """
        try:
            # Используем статические методы
            self._validate_dimensions(config.width, config.height)
            self._validate_iterations(config.iteration_count)
            self._validate_threads(config.threads)
            self._validate_output_path(config.output_path)
            self._validate_gamma(config.gamma)
            self._validate_symmetry(config.symmetry_level)
            self._validate_functions(config.functions)
            self._validate_affine_params(config.affine_params)

            # Дополнительно проверяем трансформации
            self._validate_transformations_exist(config)

            return True

        except InvalidRenderConfigError:
            return False
        except Exception:
            return False

    def _validate_transformations_exist(self, config: RenderConfig) -> None:
        """Проверить, что все трансформации существуют."""
        for func_config in config.functions:
            try:
                self.transformation_factory.create(func_config)
            except Exception as e:
                raise InvalidRenderConfigError(
                    f"Трансформация '{func_config.name}' не найдена: {e}"
                )

    @staticmethod
    def _validate_dimensions(width: int, height: int) -> None:
        """Валидировать размеры изображения."""
        if not isinstance(width, int) or not isinstance(height, int):
            raise InvalidRenderConfigError(
                f"Ширина и высота должны быть целыми числами, получены {type(width)} и {type(height)}"
            )
        if width <= 0 or height <= 0:
            raise InvalidRenderConfigError(
                f"Размеры должны быть положительными, получены {width}x{height}"
            )
        if width > 10000 or height > 10000:
            raise InvalidRenderConfigError(
                f"Размеры слишком большие, максимальный размер 10000x10000, получены {width}x{height}"
            )

    @staticmethod
    def _validate_iterations(iteration_count: int) -> None:
        """Валидировать количество итераций."""
        if not isinstance(iteration_count, int):
            raise InvalidRenderConfigError(
                f"Количество итераций должно быть целым числом, получен {type(iteration_count)}"
            )
        if iteration_count <= 0:
            raise InvalidRenderConfigError(
                f"Количество итераций должно быть > 0, получено {iteration_count}"
            )
        if iteration_count > 10_000_000:
            raise InvalidRenderConfigError(
                f"Слишком много итераций, максимально 10,000,000, получено {iteration_count}"
            )

    @staticmethod
    def _validate_threads(threads: int) -> None:
        """Валидировать количество потоков."""
        if not isinstance(threads, int):
            raise InvalidRenderConfigError(
                f"Количество потоков должно быть целым числом, получен {type(threads)}"
            )
        if threads < 1:
            raise InvalidRenderConfigError(
                f"Количество потоков должно быть >= 1, получено {threads}"
            )
        if threads > 32:
            raise InvalidRenderConfigError(
                f"Слишком много потоков, максимально 32, получено {threads}"
            )

    @staticmethod
    def _validate_output_path(output_path: str) -> None:
        """Валидировать путь для сохранения."""
        if not isinstance(output_path, str):
            raise InvalidRenderConfigError(
                f"Путь должен быть строкой, получен {type(output_path)}"
            )
        if not output_path.strip():
            raise InvalidRenderConfigError("Путь не может быть пустым")

        # Проверяем расширение
        if not output_path.lower().endswith(".png"):
            raise InvalidRenderConfigError(
                f"Поддерживается только формат PNG, получен файл: {output_path}"
            )

        # Проверяем, что директория существует или может быть создана
        dir_path = os.path.dirname(output_path) or "."
        if dir_path and not os.path.isdir(dir_path):
            try:
                os.makedirs(dir_path, exist_ok=True)
            except (OSError, PermissionError) as e:
                raise InvalidRenderConfigError(
                    f"Не удается создать директорию {dir_path}: {e!s}"
                )

    @staticmethod
    def _validate_gamma(gamma: float) -> None:
        """Валидировать значение гаммы."""
        if not isinstance(gamma, (int | float)):
            raise InvalidRenderConfigError(
                f"Гамма должна быть числом, получен {type(gamma)}"
            )
        if gamma <= 0:
            raise InvalidRenderConfigError(f"Гамма должна быть > 0, получена {gamma}")
        if not math.isfinite(gamma):
            raise InvalidRenderConfigError(
                f"Гамма должна быть конечным числом, получено {gamma}"
            )

    @staticmethod
    def _validate_symmetry(symmetry_level: int) -> None:
        """Валидировать уровень симметрии."""
        if not isinstance(symmetry_level, int):
            raise InvalidRenderConfigError(
                f"Уровень симметрии должен быть целым числом, получен {type(symmetry_level)}"
            )
        if symmetry_level < 1:
            raise InvalidRenderConfigError(
                f"Уровень симметрии должен быть >= 1, получен {symmetry_level}"
            )

    @staticmethod
    def _validate_functions(functions: list[TransformationConfig]) -> None:
        """Валидировать список функций."""
        if not isinstance(functions, list):
            raise InvalidRenderConfigError(
                f"Функции должны быть списком, получен {type(functions)}"
            )
        if not functions:
            raise InvalidRenderConfigError("Должна быть указана хотя бы одна функция")

        # Валидируем каждую конфигурацию
        for i, func in enumerate(functions):
            if not isinstance(func, TransformationConfig):
                raise InvalidRenderConfigError(
                    f"Элемент {i} должен быть TransformationConfig, получен {type(func)}"
                )
            try:
                TransformationConfigValidator.validate(func)
            except Exception as e:
                raise InvalidRenderConfigError(
                    f"Ошибка в функции {i} ({func.name}): {e!s}"
                )

    @staticmethod
    def _validate_affine_params(affine_params: list[AffineParams]) -> None:
        """Валидировать список аффинных параметров."""
        if not isinstance(affine_params, list):
            raise InvalidRenderConfigError(
                f"Аффинные параметры должны быть списком, получен {type(affine_params)}"
            )

        # Валидируем каждый набор параметров
        for i, params in enumerate(affine_params):
            if not isinstance(params, AffineParams):
                raise InvalidRenderConfigError(
                    f"Элемент {i} должен быть AffineParams, получен {type(params)}"
                )
            try:
                AffineParamsValidator.validate(params)
            except Exception as e:
                raise InvalidRenderConfigError(
                    f"Ошибка в аффинных параметрах {i}: {e!s}"
                )
