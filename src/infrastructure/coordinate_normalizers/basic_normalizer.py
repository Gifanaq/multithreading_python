# src/infrastructure/coordinate_normalizers/basic_normalizer.py
"""Нормализатор координат.
"""


from src.core.models.point import Point


class CoordinateNormalizer:
    """Нормализует координаты из диапазона [-1, 1] в пиксельные координаты.
    """

    def __init__(self, width: int, height: int) -> None:
        """Инициализировать нормализатор.

        Args:
            width: ширина целевого пространства
            height: высота целевого пространства

        """
        self.width = width
        self.height = height

    def normalize(self, point: Point) -> tuple[int, int]:
        """Нормализовать координаты.

        Args:
            point: точка в диапазоне [-1, 1]

        Returns:
            Tuple[int, int]: пиксельные координаты (x, y)

        """
        # Ограничиваем координаты
        clamped_x = max(-1.0, min(1.0, point.x))
        clamped_y = max(-1.0, min(1.0, point.y))

        # Преобразуем [-1, 1] -> [0, width-1] и [0, height-1]
        pixel_x = int((clamped_x + 1.0) * 0.5 * (self.width - 1))
        pixel_y = int((clamped_y + 1.0) * 0.5 * (self.height - 1))

        return pixel_x, pixel_y

    def is_within_bounds(self, x: int, y: int) -> bool:
        """Проверить, находятся ли координаты в пределах.

        Args:
            x: координата X
            y: координата Y

        Returns:
            bool: True если координаты в пределах

        """
        return 0 <= x < self.width and 0 <= y < self.height
