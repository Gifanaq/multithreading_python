# tests/unit/test_transformations.py
"""Тесты трансформаций."""
import math

import pytest

from src.core.factories.point_factory import PointFactory
from src.core.models.point import Point
from src.core.models.transformation_config import TransformationConfig

# Параметризация тестов
TRANSFORMATION_NAMES = ["swirl", "horseshoe", "sinusoidal", "spherical", "polar"]

TEST_POINTS = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0), (-1.0, -1.0)]


@pytest.fixture
def transformation_classes():
    """Словарь классов трансформаций."""
    from src.infrastructure.transformations.horsehoe import Horseshoe
    from src.infrastructure.transformations.polar import Polar
    from src.infrastructure.transformations.sinusoidal import Sinusoidal
    from src.infrastructure.transformations.spherical import Spherical
    from src.infrastructure.transformations.swirl import Swirl

    return {
        "swirl": Swirl,
        "horseshoe": Horseshoe,
        "sinusoidal": Sinusoidal,
        "spherical": Spherical,
        "polar": Polar,
    }


class TestTransformations:
    """Тесты трансформаций."""

    @pytest.mark.parametrize("transform_name", TRANSFORMATION_NAMES)
    def test_transformation_instantiation(self, transformation_classes, transform_name):
        """Тест создания трансформации."""
        transform_class = transformation_classes[transform_name]
        transform = transform_class()

        assert transform is not None
        assert hasattr(transform, "name")
        assert hasattr(transform, "transform")
        assert transform.name == transform_name

    @pytest.mark.parametrize("transform_name", TRANSFORMATION_NAMES)
    @pytest.mark.parametrize("x,y", TEST_POINTS)
    def test_transformation_applies(self, transformation_classes, transform_name, x, y):
        """Тест применения трансформации."""
        transform_class = transformation_classes[transform_name]
        transform = transform_class()

        point = PointFactory.create(x, y)
        result = transform.transform(point)

        # Проверки
        assert isinstance(result, Point)
        assert hasattr(result, "x")
        assert hasattr(result, "y")
        assert isinstance(result.x, float)
        assert isinstance(result.y, float)

    @pytest.mark.parametrize(
        "transform_name,test_point,expected_x,expected_y",
        [
            ("sinusoidal", (math.pi / 2, 0), 1.0, 0.0),  # sin(pi/2)=1, sin(0)=0
            ("horseshoe", (1.0, 0.0), 1.0, 0.0),  # (1-0)(1+0)/1=1, 2*1*0/1=0
            ("polar", (1.0, 0.0), 0.0, 0.0),  # theta/pi=0/pi=0, r-1=1-1=0
        ],
    )
    def test_specific_transformations(
        self, transformation_classes, transform_name, test_point, expected_x, expected_y
    ):
        """Тест конкретных трансформаций с известными результатами."""
        transform_class = transformation_classes[transform_name]
        transform = transform_class()

        point = PointFactory.create(*test_point)
        result = transform.transform(point)

        assert pytest.approx(result.x, abs=1e-5) == expected_x
        assert pytest.approx(result.y, abs=1e-5) == expected_y

    def test_transformation_factory(self, transformation_factory):
        """Тест фабрики трансформаций."""
        available = transformation_factory.get_available_transformations()

        assert len(available) >= 5  # Минимум 5 для бонуса
        assert "swirl" in available
        assert "horseshoe" in available
        assert "polar" in available

        # Проверяем создание трансформаций
        for name in ["swirl", "horseshoe", "polar"]:
            config = TransformationConfig(name=name, weight=1.0)
            transform = transformation_factory.create(config)
            assert transform.name == name
