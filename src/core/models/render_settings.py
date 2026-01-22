# src/core/models/render_settings.py
"""Настройки рендеринга изображения.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class RenderSettings:
    """Настройки рендеринга изображения."""

    gamma: float | None = None  # None - отключено
    vibrancy: float = 0.0  # 0.0-1.0
    symmetry_level: int = 1  # N >= 1

    @property
    def gamma_correction_enabled(self) -> bool:
        """Включена ли гамма-коррекция."""
        return self.gamma is not None and self.gamma > 0

    def __str__(self) -> str:
        gamma_str = f"gamma={self.gamma}" if self.gamma else "gamma=disabled"
        return f"RenderSettings({gamma_str}, vibrancy={self.vibrancy}, symmetry={self.symmetry_level})"
