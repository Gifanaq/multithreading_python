# src/infrastructure/engines/single_thread.py
"""Однопоточный движок Chaos Game.
"""
import random

from src.core.constants import BIUNIT_MAX, BIUNIT_MIN, BURN_IN_ITERATIONS
from src.core.interfaces.affine_transformer import IAffineTransformer
from src.core.interfaces.chaos_game_engine import IChaosGameEngine
from src.core.interfaces.color_blender import IColorBlender
from src.core.interfaces.color_provider import IColorProvider
from src.core.interfaces.progress_logger import IProgressLogger
from src.core.interfaces.render_buffer import IRenderBuffer
from src.core.interfaces.transform_selector import ITransformSelector
from src.core.interfaces.transformation import ITransformation
from src.core.models.color import Color
from src.core.models.point import Point
from src.core.validators.engine_config_validator import EngineConfigValidator
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


class SingleThreadEngine(IChaosGameEngine):
    """Однопоточная реализация движка Chaos Game.

    Соблюдает SRP: отвечает только за выполнение итераций Chaos Game.
    """

    def __init__(
        self,
        buffer: IRenderBuffer,
        affine_transformers: list[IAffineTransformer],
        transformations: list[ITransformation],
        color_provider: IColorProvider,
        transform_selector: ITransformSelector,
        color_blender: IColorBlender,
        progress_logger: IProgressLogger,
        seed: float = 5.0,
    ) -> None:
        """Инициализировать движок.

        Args:
            buffer: буфер для рендеринга
            affine_transformers: список аффинных преобразований
            transformations: список трансформаций
            color_provider: провайдер цветов
            transform_selector: селектор трансформаций
            color_blender: смеситель цветов
            progress_logger: логгер прогресса
            seed: seed для генератора случайных чисел

        """
        self.buffer = buffer
        self.affine_transformers = affine_transformers
        self.transformations = transformations
        self.color_provider = color_provider
        self.transform_selector = transform_selector
        self.color_blender = color_blender
        self.progress_logger = progress_logger
        self.seed = seed

        # Валидируем конфигурацию
        EngineConfigValidator.validate(
            affine_transformers, transformations, transform_selector.get_weights()
        )

    def run(self, iterations: int) -> IRenderBuffer:
        """Выполнить Chaos Game по алгоритму Фрактального Пламени.

        Args:
            iterations: общее количество итераций

        Returns:
            IRenderBuffer: буфер с результатами

        """
        logger.info("Начало Chaos Game")

        # Количество начальных точек (как в статье: iterations / 100)
        num_initial_points = iterations // 100

        # Если количество итераций слишком мало, используем хотя бы 1 точку
        if num_initial_points == 0:
            num_initial_points = 1

        # Итераций на каждую начальную точку
        iterations_per_point = iterations // num_initial_points

        # Остаток распределяем по первым точкам
        remainder = iterations % num_initial_points

        # Запускаем логирование прогресса
        self.progress_logger.start(iterations)

        completed_iterations = 0

        # Цикл по МНОЖЕСТВУ начальных точек (параллелизация, которая в данном случае последовательная)
        for point_num in range(num_initial_points):
            # Для первых remainder точек добавляем +1 итерацию
            current_iterations = iterations_per_point + (
                1 if point_num < remainder else 0
            )

            if current_iterations == 0:
                continue

            # Каждая точка имеет свой seed для воспроизводимости
            point_seed = self.seed + point_num * 1000
            rng = random.Random(point_seed)

            # Начальная точка СЛУЧАЙНАЯ в диапазоне [-1, 1]
            current_point = Point(
                x=rng.uniform(BIUNIT_MIN, BIUNIT_MAX),
                y=rng.uniform(BIUNIT_MIN, BIUNIT_MAX),
            )
            # Начальный цвет (обычно серый)
            current_color = Color(0.5, 0.5, 0.5)

            # --- ФАЗА ПРОГРЕВА (BURN-IN) ---
            # Первые 20 итераций точку не рисуем, чтобы она нашла область аттрактора
            for i in range(BURN_IN_ITERATIONS):
                # Здесь _perform_iteration возвращает НЕОГРАНИЧЕННУЮ точку.
                current_point, current_color = self._perform_iteration(
                    current_point, current_color
                )

            # --- ФАЗА РЕНДЕРИНГА ---
            for i in range(current_iterations):
                # 1. Выполняем итерацию, получаем НЕОГРАНИЧЕННУЮ точку (new_point)
                new_point, current_color = self._perform_iteration(
                    current_point, current_color
                )

                # 2. Ограничиваем координаты для записи в буфер [-1, 1]
                # Это гарантирует, что мы рисуем только то, что помещается на холст.
                clamped_x = max(BIUNIT_MIN, min(BIUNIT_MAX, new_point.x))
                clamped_y = max(BIUNIT_MIN, min(BIUNIT_MAX, new_point.y))
                clamped_point = Point(x=clamped_x, y=clamped_y)

                # 3. Добавляем ОГРАНИЧЕННУЮ точку в буфер
                # Если new_point была вне [-1, 1], она будет записана на границе.
                # Если вам нужна логика, чтобы не записывать точки вне [-1, 1]
                # (как if(newX∈[XMIN,XMAX]...), используйте это:
                if (
                    new_point.x >= BIUNIT_MIN
                    and new_point.x <= BIUNIT_MAX
                    and new_point.y >= BIUNIT_MIN
                    and new_point.y <= BIUNIT_MAX
                ):
                    self.buffer.add_point(clamped_point, current_color)

                # 4. Для СЛЕДУЮЩЕЙ итерации используем НЕОГРАНИЧЕННУЮ точку (new_point)
                # Это позволяет фракталу "дышать" и исследовать пространство, даже если
                # он временно выходит за границы рендеринга.
                current_point = new_point

                # Логируем прогресс
                completed_iterations += 1
                self.progress_logger.update(completed_iterations)

        # Завершаем логирование
        self.progress_logger.finish()

        logger.info("Chaos Game завершен")
        return self.buffer

    def _perform_iteration(self, point: Point, color: Color) -> tuple[Point, Color]:
        """Выполнить одну итерацию Chaos Game.

        Args:
            point: текущая точка
            color: текущий цвет

        Returns:
            tuple[Point, Color]: новая (НЕОГРАНИЧЕННАЯ) точка и цвет

        """
        # Выбираем случайное преобразование
        transform_index = self.transform_selector.select()

        # Применяем аффинное преобразование
        affine_transformer = self.affine_transformers[transform_index]
        transformed_point = affine_transformer.transform(point)

        # Применяем нелинейную трансформацию
        transformation = self.transformations[transform_index]
        transformed_point = transformation.transform(transformed_point)

        # Получаем цвет для этой трансформации и смешиваем
        transform_color = self.color_provider.get_color(transform_index)
        new_color = self.color_blender.blend(color, transform_color)

        return transformed_point, new_color  # ← ВОЗВРАЩАЕМ НЕОГРАНИЧЕННУЮ точку!
