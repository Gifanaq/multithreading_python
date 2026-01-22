
import pytest

# Импорт тестируемого сервиса
from src.application.services.fractal_generator_service import (
    SolidFractalGeneratorService,
)
from src.core.models.affine_params import AffineParams
from src.core.models.color import Color

# Импорт моделей
from src.core.models.render_config import RenderConfig
from src.core.models.transformation_config import TransformationConfig

# ИСПРАВЛЕНИЕ: Удален отсутствующий импорт INITIAL_POINT_COLOR

# Определяем нужную для теста константу локально
TEST_INITIAL_POINT_COLOR = Color(0.0, 0.0, 0.0)

# Импорт интерфейсов (для мокирования)




@pytest.fixture
def service():
    """Фикстура для создания SolidFractalGeneratorService."""
    return SolidFractalGeneratorService()

@pytest.fixture
def minimal_config():
    """Фикстура для минимально достаточной RenderConfig."""
    return RenderConfig(
        width=100,
        height=100,
        iteration_count=1000,
        output_path="test_out.png",
        threads=1,
        seed=42.0,
        gamma=2.2,
        gamma_correction=True,
        symmetry_level=1,
        affine_params=[AffineParams(1, 0, 0, 1, 0, 0)],
        functions=[TransformationConfig(name="mock", weight=1.0)],
        color_map="default" # Добавим, чтобы избежать ошибок при передаче
    )
