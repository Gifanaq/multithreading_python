
"""PNG рендерер для фрактальных пламен."""
import math

from PIL import Image

from src.core.exceptions import ImageSaveError, RenderingError
from src.core.interfaces.image_processor import IImageProcessor
from src.core.interfaces.image_renderer import IImageRenderer
from src.core.interfaces.render_buffer import IRenderBuffer
from src.core.models.pixel import Pixel
from src.core.models.render_settings import RenderSettings
from src.core.validators.render_settings_validator import RenderSettingsValidator
from src.shared.logging_config import get_logger

logger = get_logger(__name__)


class PNGRenderer(IImageRenderer):
    """PNG рендерер с поддержкой.

    1. Log-density display
    2. Gamma correction с vibrancy
    3. Symmetry
    4. 8-bit RGB channels
    """

    def __init__(
        self,
        settings: RenderSettings = None,
        image_processor: IImageProcessor | None = None,
    ) -> None:
        """Инициализировать рендерер.

        Args:
           settings: Настройки рендеринга. Если None, используются настройки по умолчанию.
           image_processor: Процессор для обработки изображений. Если None, создается стандартный процессор.

        """
        self.settings = settings or RenderSettings()
        self.image_processor = image_processor
        RenderSettingsValidator.validate(self.settings)

    def render(self, buffer: IRenderBuffer, output_path: str) -> None:
        """Преобразовать буфер в PNG изображение и сохранить.

        Args:
            buffer: буфер рендеринга
            output_path: путь для сохранения файла

        Raises:
            RenderingError: если не удалось создать изображение
            ImageSaveError: если не удалось сохранить изображение

        """
        try:
            logger.info(f"Начало рендеринга изображения {buffer.width}x{buffer.height}")

            # Получаем пиксели из буфера
            pixels = buffer.get_pixels()

            # Применяем симметрию если нужно
            if self.settings.symmetry_level > 1:
                pixels = self._apply_symmetry(pixels, buffer.width, buffer.height)

            # Применяем логарифмическую плотность
            processed_pixels = self._apply_log_density(pixels)

            # Применяем гамма-коррекцию если включена
            if self.settings.gamma_correction_enabled:
                processed_pixels = self._apply_gamma_correction(processed_pixels)

            # Нормализуем и конвертируем в 8-bit
            image_data = self._convert_to_8bit(processed_pixels)

            # Создаем и сохраняем изображение
            self._save_image(image_data, buffer.width, buffer.height, output_path)

            logger.info(f"Изображение сохранено: {output_path}")

        except Exception as e:
            logger.error(f"Ошибка рендеринга: {e}", exc_info=True)
            raise RenderingError(f"Не удалось отрендерить изображение: {e!s}") from e

    def set_gamma_correction(self, gamma: float | None = None) -> None:
        """Настроить гамма-коррекцию.

        Args:
            gamma: значение гаммы (None - отключить коррекцию)

        """
        self.settings = RenderSettings(
            gamma=gamma,
            vibrancy=self.settings.vibrancy,
            symmetry_level=self.settings.symmetry_level,
        )
        RenderSettingsValidator.validate(self.settings)

    def set_vibrancy(self, vibrancy: float) -> None:
        """Настроить насыщенность (vibrancy).

        Args:
            vibrancy: значение насыщенности (0.0-1.0)

        """
        self.settings = RenderSettings(
            gamma=self.settings.gamma,
            vibrancy=vibrancy,
            symmetry_level=self.settings.symmetry_level,
        )
        RenderSettingsValidator.validate(self.settings)

    def set_symmetry_level(self, level: int) -> None:
        """Настроить уровень симметрии.

        Args:
            level: уровень симметрии (N >= 1)

        """
        self.settings = RenderSettings(
            gamma=self.settings.gamma,
            vibrancy=self.settings.vibrancy,
            symmetry_level=level,
        )
        RenderSettingsValidator.validate(self.settings)

    # ПРИВАТНЫЕ МЕТОДЫ

    def _apply_symmetry(
        self, pixels: list[list[Pixel]], width: int, height: int
    ) -> list[list[Pixel]]:
        """Применить симметрию N-го порядка.

        Args:
            pixels: исходные пиксели
            width: ширина изображения
            height: высота изображения

        Returns:
            List[List[Pixel]]: пиксели с симметрией

        """
        if self.settings.symmetry_level <= 1:
            return pixels

        # Создаем новый буфер для симметричного изображения
        sym_pixels = [[Pixel() for _ in range(width)] for _ in range(height)]

        center_x = width / 2.0
        center_y = height / 2.0
        angle_step = 2 * math.pi / self.settings.symmetry_level

        for y in range(height):
            for x in range(width):
                pixel = pixels[y][x]
                if pixel.alpha == 0:
                    continue

                # Для каждой симметрии
                for k in range(self.settings.symmetry_level):
                    angle = k * angle_step

                    # Вычисляем симметричные координаты
                    dx = x - center_x
                    dy = y - center_y

                    # Поворот
                    cos_a = math.cos(angle)
                    sin_a = math.sin(angle)
                    x_rot = int(center_x + dx * cos_a - dy * sin_a)
                    y_rot = int(center_y + dx * sin_a + dy * cos_a)

                    # Проверяем границы
                    if 0 <= x_rot < width and 0 <= y_rot < height:
                        # Добавляем пиксель (усредняем с существующим)
                        existing = sym_pixels[y_rot][x_rot]
                        sym_pixels[y_rot][x_rot] = Pixel(
                            r=existing.r + pixel.r,
                            g=existing.g + pixel.g,
                            b=existing.b + pixel.b,
                            alpha=existing.alpha + pixel.alpha,
                        )

        return sym_pixels

    def _apply_log_density(self, pixels: list[list[Pixel]]) -> list[list[Pixel]]:
        """Применить логарифмическое преобразование плотности.

        Args:
            pixels: матрица пикселей

        Returns:
            List[List[Pixel]]: преобразованные пиксели

        """
        height = len(pixels)
        if height == 0:
            return pixels

        width = len(pixels[0])
        result = [[Pixel() for _ in range(width)] for _ in range(height)]

        for y in range(height):
            for x in range(width):
                pixel = pixels[y][x]

                # Пропускаем пиксели без данных
                if pixel.alpha <= 0:
                    continue

                # Логарифмическое преобразование плотности
                # log(density + 1) для избежания log(0)
                log_factor = math.log(pixel.alpha + 1.0)

                # Масштабируем цветовые каналы
                scale = log_factor / pixel.alpha
                result[y][x] = Pixel(
                    r=pixel.r * scale,
                    g=pixel.g * scale,
                    b=pixel.b * scale,
                    alpha=pixel.alpha,
                )

        return result

    def _apply_gamma_correction(self, pixels: list[list[Pixel]]) -> list[list[Pixel]]:
        """Применить гамма-коррекцию с учетом vibrancy.

        Args:
            pixels: матрица пикселей

        Returns:
            List[List[Pixel]]: скорректированные пиксели

        """
        height = len(pixels)
        if height == 0:
            return pixels

        width = len(pixels[0])
        result = [[Pixel() for _ in range(width)] for _ in range(height)]

        gamma = self.settings.gamma
        if gamma is None or gamma <= 0:
            return pixels

        gamma_inv = 1.0 / gamma

        for y in range(height):
            for x in range(width):
                pixel = pixels[y][x]

                if self.settings.vibrancy >= 1.0:
                    # Применяем гамма только к альфа-каналу, затем масштабируем цвета
                    alpha_gamma = (
                        math.pow(pixel.alpha + 1e-10, gamma_inv)
                        if pixel.alpha > 0
                        else 0
                    )
                    scale = alpha_gamma / (pixel.alpha + 1e-10)
                    result[y][x] = Pixel(
                        r=pixel.r * scale,
                        g=pixel.g * scale,
                        b=pixel.b * scale,
                        alpha=pixel.alpha,
                    )
                elif self.settings.vibrancy <= 0.0:
                    # Применяем гамма к каждому каналу независимо
                    result[y][x] = Pixel(
                        r=math.pow(pixel.r, gamma_inv) if pixel.r > 0 else 0,
                        g=math.pow(pixel.g, gamma_inv) if pixel.g > 0 else 0,
                        b=math.pow(pixel.b, gamma_inv) if pixel.b > 0 else 0,
                        alpha=pixel.alpha,
                    )
                else:
                    # Линейная интерполяция между двумя методами
                    # Применяем оба метода и интерполируем
                    alpha_gamma = (
                        math.pow(pixel.alpha + 1e-10, gamma_inv)
                        if pixel.alpha > 0
                        else 0
                    )
                    scale_from_alpha = alpha_gamma / (pixel.alpha + 1e-10)

                    r_from_alpha = pixel.r * scale_from_alpha
                    g_from_alpha = pixel.g * scale_from_alpha
                    b_from_alpha = pixel.b * scale_from_alpha

                    r_direct = math.pow(pixel.r, gamma_inv) if pixel.r > 0 else 0
                    g_direct = math.pow(pixel.g, gamma_inv) if pixel.g > 0 else 0
                    b_direct = math.pow(pixel.b, gamma_inv) if pixel.b > 0 else 0

                    # Интерполяция
                    v = self.settings.vibrancy
                    result[y][x] = Pixel(
                        r=r_from_alpha * v + r_direct * (1 - v),
                        g=g_from_alpha * v + g_direct * (1 - v),
                        b=b_from_alpha * v + b_direct * (1 - v),
                        alpha=pixel.alpha,
                    )

        return result

    def _convert_to_8bit(
        self, pixels: list[list[Pixel]]
    ) -> list[list[tuple[int, int, int]]]:
        """Конвертировать пиксели в 8-bit RGB значения.

        Args:
            pixels: матрица пикселей с float значениями

        Returns:
            List[List[Tuple[int, int, int]]]: матрица RGB значений (0-255)

        """
        height = len(pixels)
        if height == 0:
            return []

        width = len(pixels[0])
        result = [[(0, 0, 0) for _ in range(width)] for _ in range(height)]

        # Находим максимальные значения для нормализации
        max_r = 0.0
        max_g = 0.0
        max_b = 0.0

        for y in range(height):
            for x in range(width):
                pixel = pixels[y][x]
                max_r = max(max_r, pixel.r)
                max_g = max(max_g, pixel.g)
                max_b = max(max_b, pixel.b)

        # Нормализуем к диапазону 0-255
        for y in range(height):
            for x in range(width):
                pixel = pixels[y][x]



                r = int(pixel.r / max_r * 255) if max_r > 0 else 0
                g = int(pixel.g / max_g * 255) if max_g > 0 else 0
                b = int(pixel.b / max_b * 255) if max_b > 0 else 0


                # Ограничиваем значения
                r = max(0, min(255, r))
                g = max(0, min(255, g))
                b = max(0, min(255, b))

                result[y][x] = (r, g, b)

        return result

    def _save_image(
        self,
        image_data: list[list[tuple[int, int, int]]],
        width: int,
        height: int,
        output_path: str,
    ) -> None:
        """Сохранить изображение в PNG формате.

        Args:
            image_data: матрица RGB значений
            width: ширина изображения
            height: высота изображения
            output_path: путь для сохранения

        Raises:
            ImageSaveError: если не удалось сохранить изображение

        """
        try:
            # Создаем новое изображение
            image = Image.new("RGB", (width, height))

            # Заполняем пиксели
            pixels = image.load()

            for y in range(height):
                for x in range(width):
                    pixels[x, y] = image_data[y][x]

            # Сохраняем изображение
            image.save(output_path, "PNG", optimize=True)

        except Exception as e:
            logger.error(f"Ошибка сохранения изображения: {e}", exc_info=True)
            raise ImageSaveError(f"Не удалось сохранить изображение: {e!s}") from e
