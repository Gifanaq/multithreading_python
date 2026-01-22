# src/core/models/pixel.py
"""Модель пикселя в буфере рендеринга."""
from dataclasses import dataclass


@dataclass
class Pixel:
    """Пиксель в буфере рендеринга (Entity)."""

    r: float = 0.0
    g: float = 0.0
    b: float = 0.0
    alpha: float = 0.0  # Количество попаданий

    def __str__(self) -> str:
        return (
            f"Pixel(r={self.r:.3f}, g={self.g:.3f}, b={self.b:.3f}, alpha={self.alpha})"
        )
