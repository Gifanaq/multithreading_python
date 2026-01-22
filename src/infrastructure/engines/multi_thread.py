# src/infrastructure/engines/multi_thread.py
"""Многопоточный/мультипроцессный движок Chaos Game.

Использует multiprocessing для true параллелизма (CPU-bound задача).
"""
import multiprocessing as mp
import random
from concurrent.futures import ProcessPoolExecutor, as_completed

from src.core.constants import BIUNIT_MAX, BIUNIT_MIN, BURN_IN_ITERATIONS
from src.core.factories.point_factory import PointFactory
from src.core.interfaces.affine_transformer import IAffineTransformer
from src.core.interfaces.chaos_game_engine import IChaosGameEngine
from src.core.interfaces.color_provider import IColorProvider
from src.core.interfaces.render_buffer import IRenderBuffer
from src.core.interfaces.transformation import ITransformation
from src.core.models.color import Color
from src.core.models.point import Point
from src.core.validators.engine_config_validator import EngineConfigValidator
from src.infrastructure.color_blenders.average_color_blender import AverageColorBlender
from src.infrastructure.transform_selectors.weighted_selector import (
    WeightedTransformSelector,
)
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


# --- 1. ФУНКЦИЯ-РАБОТНИК (СЕРИАЛИЗУЕМАЯ) ---
# Эта функция выполняется в дочернем процессе. Она не имеет ссылки на self.
# Принимает только сериализуемые аргументы.
def _process_worker(
    process_id: int,
    iterations: int,
    affine_transformers: list[IAffineTransformer],
    transformations: list[ITransformation],
    color_provider: IColorProvider,
    cumulative_weights: list[float],
    seed: float,
    width: int,
    height: int,
) -> list[float]:
    """Выполнить итерации Chaos Game в одном процессе.

    Возвращает локальный плоский буфер (List[float]) для слияния.
    """
    # Локальные переменные и объекты, которые не нужно передавать
    color_blender = AverageColorBlender()

    # Инициализируем локальный плоский буфер (для накопления данных)
    buffer_data = [0.0] * (width * height * 4)

    # Создаем локальный генератор случайных чисел с уникальным seed
    rng = random.Random(seed + process_id)

    # Начальная точка и цвет
    current_point = PointFactory.create_random(rng, BIUNIT_MIN, BIUNIT_MAX)
    current_color = Color(0.5, 0.5, 0.5)

    # --- ЛОКАЛЬНАЯ ИТЕРАЦИЯ (аналог _perform_iteration) ---
    def _perform_iteration_local(
        point: Point, color: Color, rng: random.Random
    ) -> tuple[Point, Color]:
        # Выбираем случайное преобразование
        r = rng.random()
        transform_index = 0
        for i, cumulative in enumerate(cumulative_weights):
            if r <= cumulative:
                transform_index = i
                break

        # Применяем аффинное и нелинейное преобразования
        transformed_point = affine_transformers[transform_index].transform(point)
        transformed_point = transformations[transform_index].transform(
            transformed_point
        )

        # Получаем и смешиваем цвет
        transform_color = color_provider.get_color(transform_index)
        new_color = color_blender.blend(color, transform_color)

        return transformed_point, new_color

    # --- ЛОКАЛЬНАЯ ЗАПИСЬ В ПЛОСКИЙ БУФЕР (аналог _add_to_flat_buffer) ---
    def _add_to_flat_buffer_local(
        buffer_data: list[float], width: int, height: int, point: Point, color: Color
    ) -> None:
        # Нормализуем координаты
        x_norm = max(-1.0, min(1.0, point.x))
        y_norm = max(-1.0, min(1.0, point.y))

        # Преобразуем [-1, 1] -> [0, width-1] и [0, height-1]
        pixel_x = int((x_norm + 1.0) * 0.5 * (width - 1))
        pixel_y = int((y_norm + 1.0) * 0.5 * (height - 1))

        # Проверяем границы
        if not (0 <= pixel_x < width and 0 <= pixel_y < height):
            return

        # Вычисляем индекс и добавляем значения
        idx = (pixel_y * width + pixel_x) * 4

        buffer_data[idx] += color.r
        buffer_data[idx + 1] += color.g
        buffer_data[idx + 2] += color.b
        buffer_data[idx + 3] += 1.0  # Alpha (счетчик попаданий)

    # --- ФАЗА ПРОГРЕВА (BURN-IN) ---
    for _ in range(BURN_IN_ITERATIONS):
        current_point, current_color = _perform_iteration_local(
            current_point, current_color, rng
        )

    # --- ФАЗА РЕНДЕРИНГА (ОСНОВНОЙ ЦИКЛ) ---
    for _ in range(iterations):
        current_point, current_color = _perform_iteration_local(
            current_point, current_color, rng
        )

        # Проверка границ для записи
        if (
            current_point.x >= BIUNIT_MIN
            and current_point.x <= BIUNIT_MAX
            and current_point.y >= BIUNIT_MIN
            and current_point.y <= BIUNIT_MAX
        ):
            _add_to_flat_buffer_local(
                buffer_data, width, height, current_point, current_color
            )

    return buffer_data


# --- 2. ОБНОВЛЕННЫЙ КЛАСС MultiProcessEngine ---


class MultiProcessEngine(IChaosGameEngine):
    """Мультипроцессный движок Chaos Game.

    Использует ProcessPoolExecutor для истинного параллелизма.
    """

    def __init__(
        self,
        buffer: IRenderBuffer,
        affine_transformers: list[IAffineTransformer],
        transformations: list[ITransformation],
        color_provider: IColorProvider,
        weights: list[float],
        num_processes: int | None = None,
        seed: float = 5.0,
        chunk_size: int = 1000,
    ) -> None:
        """Инициализировать мультипроцессный движок.
        """
        self.buffer = buffer
        self.affine_transformers = affine_transformers
        self.transformations = transformations
        self.color_provider = color_provider
        self.weights = weights
        self.seed = seed
        self.chunk_size = chunk_size

        # Размеры буфера, чтобы передать их рабочим
        self.buffer_dimensions = (buffer.width, buffer.height)

        # Определяем количество процессов
        # В Production-коде количество процессов должно быть равно -t
        # (в вашем случае 4), но не mp.cpu_count() - 1,
        # так как это задается через DI. Используем num_processes, если задано.
        # Если num_processes=None, то mp.cpu_count() - 1 - это логика по умолчанию.
        if num_processes is None:
            self.num_processes = max(1, mp.cpu_count() - 1)
        else:
            # Это должно быть значение из RenderConfig.threads (в вашем случае 4)
            self.num_processes = num_processes

        # Валидируем конфигурацию
        EngineConfigValidator.validate(affine_transformers, transformations, weights)

        # Создаем селектор и смеситель цветов (они используются только в главном процессе для инициализации)
        self.transform_selector = WeightedTransformSelector(weights, seed)
        self.color_blender = AverageColorBlender()

        # Сохраняем веса для сериализации (ТОЛЬКО ЧИСЛА)
        self.normalized_weights = [w / sum(weights) for w in weights]
        self.cumulative_weights = []
        cumulative = 0.0
        for w in self.normalized_weights:
            cumulative += w
            self.cumulative_weights.append(cumulative)

        logger.info(
            f"Создан MultiProcessEngine с {self.num_processes} процессами, "
            f"{len(affine_transformers)} преобразованиями"
        )

    def run(self, iterations: int) -> IRenderBuffer:
        """Выполнить Chaos Game в нескольких процессах.
        """
        if iterations <= 0:
            raise ValueError(
                f"Количество итераций должно быть > 0, получено {iterations}"
            )

        logger.info(
            f"Начало многопроцессного Chaos Game: "
            f"{iterations:,} итераций, {self.num_processes} процессов"
        )



        # ВАЖНО: Определяем количество задач по количеству процессов
        # Каждая задача выполняет равное количество итераций (или почти равное)
        tasks = []

        # Распределяем итерации между процессами
        base_iterations = iterations // self.num_processes
        remainder = iterations % self.num_processes

        current_iteration_count = 0
        for process_id in range(self.num_processes):
            process_iterations = base_iterations + (1 if process_id < remainder else 0)

            if process_iterations > 0:
                tasks.append((process_id, process_iterations))
                current_iteration_count += process_iterations

        logger.debug(
            f"Разбивка: {len(tasks)} процессов, общее итераций {current_iteration_count:,}"
        )

        # Запускаем процессы
        results = []
        with ProcessPoolExecutor(max_workers=self.num_processes) as executor:
            # Запускаем задачи
            future_to_task = {
                executor.submit(
                    _process_worker,  # <-- ВЫЗЫВАЕМ СЕРИАЛИЗУЕМУЮ ФУНКЦИЮ
                    process_id,
                    process_iterations,
                    # Передача сериализуемых данных
                    self.affine_transformers,
                    self.transformations,
                    self.color_provider,
                    self.cumulative_weights,
                    self.seed,
                    self.buffer_dimensions[0],  # width
                    self.buffer_dimensions[1],  # height
                ): (process_id, process_iterations)
                for process_id, process_iterations in tasks
            }

            # Собираем результаты
            completed = 0
            for future in as_completed(future_to_task):
                process_id, process_iterations = future_to_task[future]
                try:
                    process_buffer = (
                        future.result()
                    )  # <-- Получаем плоский список данных
                    results.append(process_buffer)
                    completed += process_iterations

                    # Логируем прогресс
                    progress = (completed / iterations) * 100
                    logger.info(
                        f"Процесс {process_id} завершен: "
                        f"{process_iterations:,} итераций "
                        f"(всего {progress:.1f}%)"
                    )

                except Exception as e:
                    logger.error(f"Ошибка в процессе {process_id}: {e}", exc_info=True)
                    # ВАЖНО: Если дочерний процесс упал, мы должны вызвать исключение
                    raise

        # Объединяем результаты всех процессов
        logger.info("Объединение результатов всех процессов...")
        # Убедитесь, что _merge_results теперь принимает List[List[float]]
        self._merge_results(results)

        logger.info(
            f"Многопроцессный Chaos Game завершен: "
            f"{iterations:,} итераций, {len(results)} процессов"
        )

        return self.buffer

    # --- УДАЛЕНЫ _run_process и _perform_iteration, поскольку они перенесены в _process_worker ---

    # --- СТАРЫЕ МЕТОДЫ ОБЪЕДИНЕНИЯ (ИЗМЕНЕНЫ) ---



    def _merge_results(self, results: list[list[float]]) -> None:
        """Объединить результаты всех процессов в основной буфер.

        Args:
            results: список плоских буферов от каждого процесса (List[List[float]])

        """
        height = self.buffer.height
        width = self.buffer.width

        # Проверяем, поддерживает ли буфер метод merge_buffer (который принимает пиксели)
        # Если буфер не поддерживает merge_buffer (и не является потокобезопасным),
        # мы вынуждены вызывать add_pixel на главном потоке.

        # ВАЖНО: Мы исходим из того, что self.buffer (ThreadSafeRenderBuffer)
        # имеет метод add_pixel/merge_buffer, который является потокобезопасным (с блокировкой).
        # Поскольку мы объединяем результаты в ГЛАВНОМ процессе, блокировка не обязательна,
        # но мы используем метод, который вызывает add_pixel/merge_buffer для чистоты API.

        total_points = 0
        for buffer_data in results:
            # Вызываем метод, который берет плоский буфер и вызывает self.buffer.add_pixel
            points_added = self._add_flat_buffer_to_buffer(buffer_data, width, height)
            total_points += points_added

        logger.debug(f"Объединено {total_points:,} точек из {len(results)} процессов")

    def _flat_buffer_to_pixels(
        self, buffer_data: list[float], width: int, height: int
    ) -> list[list[float]]:
        # Этот метод больше не нужен, так как мы используем _add_flat_buffer_to_buffer
        pass

    def _add_flat_buffer_to_buffer(
        self, buffer_data: list[float], width: int, height: int
    ) -> int:
        """Добавить данные из плоского буфера в основной буфер.

        ВНИМАНИЕ: Это медленный последовательный шаг,
        но он необходим, если основной буфер не использует общую память.
        """
        points_added = 0

        # Мы используем ThreadSafeRenderBuffer, который является потокобезопасным,
        # поэтому нам нужно вызвать его метод add_pixel/add_point.

        for y in range(height):
            for x in range(width):
                idx = (y * width + x) * 4
                alpha = buffer_data[idx + 3]

                if alpha > 0:
                    # Усредненный цвет из локального буфера
                    r = buffer_data[idx] / alpha
                    g = buffer_data[idx + 1] / alpha
                    b = buffer_data[idx + 2] / alpha

                    self.buffer.add_pixel(x, y, r, g, b, alpha)


                    points_added += 1  # Считаем только уникальные пиксели

        return points_added
