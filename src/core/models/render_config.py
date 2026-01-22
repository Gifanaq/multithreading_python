# src/core/models/render_config.py
"""Модель конфигурации рендеринга."""
from dataclasses import dataclass, field

from src.core.models.affine_params import AffineParams
from src.core.models.transformation_config import TransformationConfig


@dataclass(frozen=True)
class RenderConfig:
    """Конфигурация рендеринга (Value Object)."""

    width: int = 1920
    height: int = 1080
    seed: float = 5.0
    iteration_count: int = 2500
    output_path: str = "result.png"
    threads: int = 1
    affine_params: list[AffineParams] = field(default_factory=list)
    functions: list[TransformationConfig] = field(default_factory=list)
    gamma_correction: bool = False
    gamma: float = 2.2
    symmetry_level: int = 1

    @property
    def total_pixels(self) -> int:
        """Общее количество пикселей."""
        return self.width * self.height

    def __str__(self) -> str:
        return (
            f"RenderConfig(size={self.width}x{self.height}, "
            f"iterations={self.iteration_count}, "
            f"functions={len(self.functions)}, "
            f"threads={self.threads})"
        )
