from unittest.mock import MagicMock

import pytest

from src.core.exceptions import DomainError
from src.core.models.color import Color
from src.core.models.point import Point
from src.infrastructure.engines.single_thread import SingleThreadEngine


@pytest.fixture
def mock_dependencies(mocker):
    """Фикстура для мокирования всех зависимостей SingleThreadEngine.

    Возвращает словарь с моками для удобного доступа.
    """
    # Мокируем все интерфейсы (I... - это интерфейсы)
    buffer = MagicMock()
    affine_transformer = MagicMock()
    transformation = MagicMock()
    color_provider = MagicMock()
    transform_selector = MagicMock()
    color_blender = MagicMock()
    progress_logger = MagicMock()

    # 1. Настройка Selector: всегда выбирает индекс 0
    transform_selector.select.return_value = 0
    transform_selector.get_weights.return_value = [1.0] # Для валидатора

    # 2. Настройка AffineTransformer: всегда смещает точку на (1.0, 1.0)
    def mock_affine_transform(point):
        return Point(x=point.x + 1.0, y=point.y + 1.0)
    affine_transformer.transform.side_effect = mock_affine_transform

    # 3. Настройка Transformation: всегда смещает точку на (0.5, 0.5)
    def mock_non_linear_transform(point):
        return Point(x=point.x + 0.5, y=point.y + 0.5)
    transformation.transform.side_effect = mock_non_linear_transform

    # 4. Настройка ColorProvider: возвращает "красный"
    color_provider.get_color.return_value = Color(1.0, 0.0, 0.0)

    # 5. Настройка ColorBlender: возвращает "синий"
    color_blender.blend.return_value = Color(0.0, 0.0, 1.0)

    # 6. Мокируем валидатор, чтобы он не выбрасывал ошибок при инициализации
    mocker.patch(
        "src.infrastructure.engines.single_thread.EngineConfigValidator.validate",
        return_value=True
    )

    return {
        "buffer": buffer,
        "affine_transformers": [affine_transformer],
        "transformations": [transformation],
        "color_provider": color_provider,
        "transform_selector": transform_selector,
        "color_blender": color_blender,
        "progress_logger": progress_logger,
        # Сохраняем ссылки на моки для проверки вызовов
        "affine_mock": affine_transformer,
        "transform_mock": transformation
    }

@pytest.fixture
def engine(mock_dependencies):
    """Фикстура для создания SingleThreadEngine с мокированными зависимостями."""
    return SingleThreadEngine(
        buffer=mock_dependencies["buffer"],
        affine_transformers=mock_dependencies["affine_transformers"],
        transformations=mock_dependencies["transformations"],
        color_provider=mock_dependencies["color_provider"],
        transform_selector=mock_dependencies["transform_selector"],
        color_blender=mock_dependencies["color_blender"],
        progress_logger=mock_dependencies["progress_logger"],
        seed=123.0
    )





def test_engine_initialization_with_validation_failure(mocker, mock_dependencies):
    """Проверка, что ошибка валидации приводит к исключению."""
    # Мокируем валидатор, чтобы он выбросил ошибку
    mocker.patch(
        "src.infrastructure.engines.single_thread.EngineConfigValidator.validate",
        side_effect=DomainError("Test Error")
    )

    # Инициализация должна упасть
    with pytest.raises(DomainError, match="Test Error"):
        SingleThreadEngine(
            buffer=mock_dependencies["buffer"],
            affine_transformers=mock_dependencies["affine_transformers"],
            transformations=mock_dependencies["transformations"],
            color_provider=mock_dependencies["color_provider"],
            transform_selector=mock_dependencies["transform_selector"],
            color_blender=mock_dependencies["color_blender"],
            progress_logger=mock_dependencies["progress_logger"],
            seed=123.0
        )








