# src/infrastructure/renderers/factories/render_buffer_factory.py
"""Фабрика для создания буферов рендеринга.
"""


from src.core.interfaces.render_buffer import IRenderBuffer
from src.infrastructure.renderers.render_buffer import RenderBuffer
from src.infrastructure.renderers.thread_safe_renderer_bufer import (
    ThreadSafeRenderBuffer,
)


class RenderBufferFactory:
    """Фабрика для создания буферов рендеринга."""

    def create(
        self, width: int, height: int, buffer_type: str = "basic"
    ) -> IRenderBuffer:
        """Создать буфер рендеринга.

        Args:
            width: ширина буфера
            height: высота буфера
            buffer_type: тип буфера ('basic' или 'thread_safe')

        Returns:
            IRenderBuffer: созданный буфер

        Raises:
            ValueError: если тип буфера не поддерживается

        """
        if buffer_type == "basic":
            buffer = RenderBuffer(width, height)
        elif buffer_type == "thread_safe":
            buffer = ThreadSafeRenderBuffer(width, height)
        else:
            raise ValueError(
                f"Неизвестный тип буфера: '{buffer_type}'. "
                f"Доступные: 'basic', 'thread_safe'"
            )

        return buffer
