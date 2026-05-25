"""
Генерация тестовых данных для бенчмарков.
Seed зафиксирован (42) для воспроизводимости результатов.
"""

import numpy as np

np.random.seed(42)

# ──────────────── Размеры входных данных ────────────────
# Основные размеры для алгоритмов O(n), O(n log n), O(n²)
SIZES_MAIN = [100, 500, 1_000, 2_000, 3_000, 5_000, 7_000]

# Дополнительные крупные размеры (только для O(n) и O(n log n))
SIZES_LARGE = [15_000, 50_000, 100_000]

# Все размеры для линейных алгоритмов
SIZES_LINEAR = SIZES_MAIN + SIZES_LARGE

# Размеры матриц для O(n³) (n — размер стороны квадратной матрицы)
SIZES_MATRIX = [10, 20, 30, 40, 50, 60, 70, 80]

# Размеры для O(2ⁿ): n — непосредственно аргумент Фибоначчи
SIZES_EXP = list(range(5, 31))  # от 5 до 30 включительно


def random_array(size: int) -> list:
    """Случайный массив целых чисел в диапазоне [0, size*10]."""
    return list(np.random.randint(0, size * 10, size=size))


def sorted_array(size: int) -> list:
    """Отсортированный (возрастающий) массив."""
    return list(range(size))


def reverse_sorted_array(size: int) -> list:
    """Обратно отсортированный (убывающий) массив — худший случай для bubble/insertion."""
    return list(range(size, 0, -1))


def random_matrix(size: int) -> list:
    """
    Квадратная матрица size×size со случайными целыми значениями [-10, 10].
    Возвращает список списков (не NumPy), чтобы замерять наш собственный код.
    """
    return [[int(v) for v in row]
            for row in np.random.randint(-10, 10, size=(size, size))]


def get_profiles(size: int) -> dict:
    """
    Возвращает словарь из трёх профилей входных данных для заданного размера:
      - 'random'  — случайный (средний случай)
      - 'sorted'  — отсортированный (лучший случай для bubble/insertion)
      - 'reverse' — обратно отсортированный (худший случай для bubble/insertion)
    """
    return {
        'random':  random_array(size),
        'sorted':  sorted_array(size),
        'reverse': reverse_sorted_array(size),
    }
