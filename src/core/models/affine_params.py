# src/core/models/affine_params.py
"""Модель параметров аффинного преобразования."""
from dataclasses import dataclass


@dataclass(frozen=True)
class AffineParams:
    """Параметры аффинного преобразования (Value Object)."""

    a: float
    b: float
    c: float
    d: float
    e: float
    f: float

    def __str__(self) -> str:
        return (
            f"AffineParams(a={self.a:.3f}, b={self.b:.3f}, c={self.c:.3f}, "
            f"d={self.d:.3f}, e={self.e:.3f}, f={self.f:.3f})"
        )
