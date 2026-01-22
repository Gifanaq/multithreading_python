# src/core/exceptions.py
"""Доменные исключения."""


class DomainError(Exception):
    """Базовое исключение домена."""



class InvalidPointError(DomainError):
    """Ошибка валидации точки."""



class InvalidColorError(DomainError):
    """Ошибка валидации цвета."""



class InvalidPixelError(DomainError):
    """Ошибка валидации пикселя."""



class InvalidAffineParamsError(DomainError):
    """Ошибка валидации аффинных параметров."""



class InvalidTransformationConfigError(DomainError):
    """Ошибка валидации конфигурации трансформации."""



class InvalidRenderConfigError(DomainError):
    """Ошибка валидации конфигурации рендеринга."""



class RenderingError(DomainError):
    """Ошибка рендеринга изображения."""



class ImageSaveError(DomainError):
    """Ошибка сохранения изображения."""



class InvalidGammaError(DomainError):
    """Некорректное значение гаммы."""



class InvalidSymmetryError(DomainError):
    """Некорректный уровень симметрии."""



class InvalidVibrancyError(DomainError):
    """Некорректное значение насыщенности."""

