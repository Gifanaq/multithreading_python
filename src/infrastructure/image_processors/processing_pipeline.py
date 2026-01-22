# src/infrastructure/image_processors/processing_pipeline.py
"""Конвейер обработки изображений.
"""


from src.core.interfaces.image_processor import IImageProcessor
from src.core.models.pixel import Pixel


class ProcessingPipeline(IImageProcessor):
    """Конвейер для последовательной обработки изображений.

    Реализует паттерн Chain of Responsibility.
    """

    def __init__(self) -> None:
        """Инициализировать конвейер."""
        self.processors: list[IImageProcessor] = []

    def add_processor(self, processor: IImageProcessor) -> None:
        """Добавить обработчик в конвейер.

        Args:
            processor: обработчик изображений

        """
        self.processors.append(processor)

    def process(self, pixels: list[list[Pixel]]) -> list[list[Pixel]]:
        """Применить все обработчики последовательно.

        Args:
            pixels: исходная матрица пикселей

        Returns:
            List[List[Pixel]]: обработанная матрица

        """
        result = pixels

        for i, processor in enumerate(self.processors):
            result = processor.process(result)

        return result

    def clear(self) -> None:
        """Очистить конвейер."""
        self.processors.clear()
