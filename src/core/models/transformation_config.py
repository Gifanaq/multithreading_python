# src/core/models/transformation_config.py
"""Модель конфигурации трансформации."""
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class TransformationConfig:
    """Конфигурация трансформации (Value Object)."""

    name: str
    weight: float = 1.0
    params: dict[str, Any] | None = None

    def __str__(self) -> str:
        params_str = f", params={self.params}" if self.params else ""
        return f"TransformationConfig(name='{self.name}', weight={self.weight}{params_str})"
