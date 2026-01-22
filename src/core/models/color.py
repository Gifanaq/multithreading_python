# src/core/models/color.py
"""Модель цвета в RGB."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Color:
    """Цвет в RGB (Value Object)."""

    r: float  # 0.0 - 1.0
    g: float
    b: float

    def __str__(self) -> str:
        return f"Color(r={self.r:.3f}, g={self.g:.3f}, b={self.b:.3f})"
