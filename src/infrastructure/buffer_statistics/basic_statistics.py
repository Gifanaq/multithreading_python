# src/infrastructure/buffer_statistics/basic_statistics.py
"""Статистика для буфера рендеринга.
"""


from src.core.models.pixel import Pixel


class BufferStatistics:
    """Вычисляет статистику для буфера рендеринга.
    """

    @staticmethod
    def calculate(pixels: list[list[Pixel]], width: int, height: int) -> dict:
        """Рассчитать статистику буфера.

        Args:
            pixels: матрица пикселей
            width: ширина буфера
            height: высота буфера

        Returns:
            dict: статистика буфера

        """
        total_hits = 0
        max_density = 0.0
        total_color_r = 0.0
        total_color_g = 0.0
        total_color_b = 0.0

        for y in range(height):
            for x in range(width):
                pixel = pixels[y][x]
                total_hits += int(pixel.alpha)
                max_density = max(max_density, pixel.alpha)
                total_color_r += pixel.r
                total_color_g += pixel.g
                total_color_b += pixel.b

        total_pixels = width * height
        average_density = total_hits / total_pixels if total_pixels > 0 else 0
        fill_percentage = (total_hits / total_pixels * 100) if total_pixels > 0 else 0

        return {
            "width": width,
            "height": height,
            "total_pixels": total_pixels,
            "total_hits": total_hits,
            "max_density": max_density,
            "average_density": average_density,
            "fill_percentage": fill_percentage,
            "total_color_r": total_color_r,
            "total_color_g": total_color_g,
            "total_color_b": total_color_b,
        }

    @staticmethod
    def get_pixel_statistics(
        pixels: list[list[Pixel]], x: int, y: int, width: int, height: int
    ) -> dict:
        """Получить статистику для конкретного пикселя.

        Args:
            pixels: матрица пикселей
            x: координата X
            y: координата Y
            width: ширина буфера
            height: высота буфера

        Returns:
            dict: статистика пикселя

        """
        if 0 <= x < width and 0 <= y < height:
            pixel = pixels[y][x]
            return {
                "x": x,
                "y": y,
                "r": pixel.r,
                "g": pixel.g,
                "b": pixel.b,
                "alpha": pixel.alpha,
                "intensity": (
                    (pixel.r + pixel.g + pixel.b) / 3.0 if pixel.alpha > 0 else 0
                ),
            }
        return {}
