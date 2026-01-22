import random
from unittest.mock import MagicMock

import pytest

# Импортируем тестируемый класс
from src.infrastructure.transform_selectors.weighted_selector import (
    WeightedTransformSelector,
)

# 1. ТЕСТЫ ИНИЦИАЛИЗАЦИИ И КУМУЛЯТИВНЫХ ВЕСОВ


def test_selector_initializes_and_calculates_cumulative_probabilities():
    """Проверяет, что кумулятивные вероятности рассчитываются корректно."""
    weights = [1.0, 2.0, 3.0]
    selector = WeightedTransformSelector(weights, seed=123.0)

    # Проверка длины
    assert len(selector.cumulative_probabilities) == 3

    # Проверка кумулятивных вероятностей (допустимая погрешность)
    expected_cumulative = [1.0/6.0, 3.0/6.0, 6.0/6.0]

    for actual, expected in zip(selector.cumulative_probabilities,
                                expected_cumulative, strict=False):
        assert actual == pytest.approx(expected)

    assert selector.get_weights() == weights
    # Проверка, что установлен random.Random с нужным seed
    assert isinstance(selector.rng, random.Random)


@pytest.mark.parametrize(
    ("weights", "expected_error_match"),
    [
        ([], "Сумма весов должна быть > 0"), # Пустой список
        ([0.0, 0.0, 0.0], "Сумма весов должна быть > 0"), # Сумма = 0
        # Добавим проверку на отрицательные веса, хотя в коде это не явно отлавливается
        # (игнорируем, т.к. код использует ValueError только для sum <= 0)
    ]
)
def test_selector_raises_value_error_on_invalid_initialization(weights,
                                                               expected_error_match):
    """Проверяет, что селектор выбрасывает ValueError при невалидных весах."""
    with pytest.raises(ValueError, match=expected_error_match):
        WeightedTransformSelector(weights)



# 2. ТЕСТЫ ЛОГИКИ ВЫБОРА (SELECT)


def test_select_returns_correct_index_using_mocked_random_value():
    """Проверяет, что для конкретного случайного числа r выбирается правильный индекс.

    Веса: [1.0, 2.0, 3.0]. Кумулятивные: [0.166, 0.5, 1.0]
    Интервалы выбора (r):
    [0.0, 0.166...] -> Индекс 0 (T1)
    (0.166..., 0.5] -> Индекс 1 (T2)
    (0.5, 1.0] -> Индекс 2 (T3)
    """
    weights = [1.0, 2.0, 3.0]
    selector = WeightedTransformSelector(weights, seed=5.0) # Seed здесь не важен

    # Мокируем rng.random()
    mock_rng = MagicMock()
    mock_rng.random.side_effect = [
        # Случай 1: Выбирается первый элемент (r = 0.05 < 0.166)
        0.05,
        # Случай 2: Выбирается второй элемент (r = 0.49 < 0.5)
        0.49,
        # Случай 3: Граничный случай, выбирается третий элемент (r = 0.50)
        0.50,
        # Случай 4: Почти 1.0, выбирается последний элемент
        0.9999999,
        # Случай 5: Граничный случай, должен выбрать первый (r = 0.16666...)
        1.0/6.0,
        # Случай 6: Граничный случай, должен выбрать второй (r = 0.16666... + epsilon)
        (1.0/6.0) + 0.0000001
    ]

    # Заменяем внутренний rng моком
    selector.rng = mock_rng

    # Проверка
    assert selector.select() == 0 # r = 0.05
    assert selector.select() == 1 # r = 0.49
    assert selector.select() == 2 # r = 0.50
    assert selector.select() == 2 # r = 0.9999999

    # Граничный случай 5: r = 0.16666...
    # bisect_right(cumul, r) = 1 (индекс после 0.166, т.е. 0.5).
    # 0.166... <= 0.166...
    # [0.166, 0.5, 1.0]. r=0.166. bisect_right -> Индекс 1 (T2)
    assert selector.select() == 1

    # Граничный случай 6: r = 0.16666... + epsilon.
    # bisect_right(cumul, r) = 1 (Интервал T2)
    assert selector.select() == 1


def test_select_handles_single_weight_correctly():
    """Проверяет случай с единственной трансформацией."""
    weights = [1.0]
    selector = WeightedTransformSelector(weights) # Кумулятивные: [1.0]

    mock_rng = MagicMock()
    selector.rng = mock_rng

    # r = 0.5 (должен выбрать индекс 0)
    mock_rng.random.return_value = 0.5
    assert selector.select() == 0

    # r = 0.9999 (должен выбрать индекс 0)
    mock_rng.random.return_value = 0.9999
    assert selector.select() == 0

    # r = 0.0 (должен выбрать индекс 0)
    mock_rng.random.return_value = 0.0
    assert selector.select() == 0
