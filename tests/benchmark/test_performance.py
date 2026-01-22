# tests/benchmark/test_performance.py
"""Тесты производительности."""

import pytest


class TestPerformance:
    """Тесты производительности."""

    @pytest.mark.benchmark(min_rounds=3, max_time=60.0)
    def test_single_thread_performance(self, benchmark):
        """Бенчмарк однопоточного движка."""
        from src.core.models.affine_params import AffineParams
        from src.infrastructure.affine_transformers.affine_transformer import (
            AffineTransformer,
        )
        from src.infrastructure.color_blenders.average_color_blender import (
            AverageColorBlender,
        )
        from src.infrastructure.color_providers.basic_color_provider import (
            BasicColorProvider,
        )
        from src.infrastructure.engines.single_thread import SingleThreadEngine
        from src.infrastructure.progress_loggers.percentage_progress_logger import (
            PercentageProgressLogger,
        )
        from src.infrastructure.renderers.render_buffer import RenderBuffer
        from src.infrastructure.transform_selectors.weighted_selector import (
            WeightedTransformSelector,
        )
        from src.infrastructure.transformations.factory import TransformationFactory

        # Подготовка
        buffer = RenderBuffer(width=100, height=100)

        factory = TransformationFactory()
        transformations = [
            factory.create(type("Config", (), {"name": "swirl", "weight": 1.0})()),
            factory.create(type("Config", (), {"name": "horseshoe", "weight": 0.8})()),
        ]

        affine_transformers = [
            AffineTransformer(AffineParams(0.5, 0.1, 0.0, -0.1, 0.5, 0.0)),
            AffineTransformer(AffineParams(0.4, -0.2, 0.1, 0.2, 0.4, -0.1)),
        ]

        color_provider = BasicColorProvider(seed=42)
        transform_selector = WeightedTransformSelector([1.0, 0.8], seed=42)
        color_blender = AverageColorBlender()
        progress_logger = PercentageProgressLogger()

        engine = SingleThreadEngine(
            buffer=buffer,
            affine_transformers=affine_transformers,
            transformations=transformations,
            color_provider=color_provider,
            transform_selector=transform_selector,
            color_blender=color_blender,
            progress_logger=progress_logger,
            seed=42,
        )

        # Бенчмарк
        def run_engine():
            return engine.run(1000000)

        result = benchmark(run_engine)

        # Проверки
        assert result is not None
        pixels = buffer.get_pixels()
        assert len(pixels) == 100
        assert len(pixels[0]) == 100

    @pytest.mark.benchmark(min_rounds=2, max_time=60.0)
    @pytest.mark.parametrize("threads", [1, 2, 4])
    def test_multi_thread_scaling(self, benchmark, threads):
        """Тест масштабирования многопоточного движка."""
        # Только если threads > 1 и система поддерживает
        if threads > 1:
            import multiprocessing

            if multiprocessing.cpu_count() < threads:
                pytest.skip("Not enough CPU cores")

        from src.core.models.affine_params import AffineParams
        from src.infrastructure.affine_transformers.affine_transformer import (
            AffineTransformer,
        )
        from src.infrastructure.color_providers.basic_color_provider import (
            BasicColorProvider,
        )
        from src.infrastructure.engines.multi_thread import MultiProcessEngine
        from src.infrastructure.renderers.render_buffer import RenderBuffer
        from src.infrastructure.transformations.factory import TransformationFactory

        # Подготовка
        buffer = RenderBuffer(width=100, height=100)

        factory = TransformationFactory()
        transformations = [
            factory.create(type("Config", (), {"name": "swirl", "weight": 1.0})()),
            factory.create(type("Config", (), {"name": "horseshoe", "weight": 0.8})()),
        ]

        affine_transformers = [
            AffineTransformer(AffineParams(0.5, 0.1, 0.0, -0.1, 0.5, 0.0)),
            AffineTransformer(AffineParams(0.4, -0.2, 0.1, 0.2, 0.4, -0.1)),
        ]

        color_provider = BasicColorProvider(seed=42)
        weights = [1.0, 0.8]

        engine = MultiProcessEngine(
            buffer=buffer,
            affine_transformers=affine_transformers,
            transformations=transformations,
            color_provider=color_provider,
            weights=weights,
            num_processes=threads,
            seed=42,
            chunk_size=100,
        )

        # Бенчмарк
        def run_engine():
            return engine.run(1000000)

        result = benchmark(run_engine)

        # Проверки
        assert result is not None
