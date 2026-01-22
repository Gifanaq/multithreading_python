# src/core/models/point.py
"""Модель точки в 2D пространстве."""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Point:
    """Точка в 2D пространстве (Value Object)."""

    x: float
    y: float

    @property
    def norm(self) -> float:
        """Норма (расстояние от начала координат)."""
        return math.sqrt(self.x * self.x + self.y * self.y)

    @property
    def angle(self) -> float:
        """Угол в радианах."""
        if self.x == 0 and self.y == 0:
            return 0.0
        return math.atan2(self.y, self.x)

    def __str__(self) -> str:
        return f"Point(x={self.x:.3f}, y={self.y:.3f})"
