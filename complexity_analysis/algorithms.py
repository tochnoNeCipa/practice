"""
Реализации алгоритмов для анализа вычислительной сложности.
Каждая функция содержит docstring с теоретической сложностью.
"""


# ─────────────────────────── O(1) ───────────────────────────

def constant_access(arr, idx=0):
    """
    Доступ к элементу массива по индексу.
    Time: O(1), Space: O(1).
    """
    return arr[idx]


# ─────────────────────────── O(log n) ───────────────────────────

def binary_search(arr, target):
    """
    Двоичный поиск в отсортированном массиве.
    Time: O(log n), Space: O(1).
    Возвращает индекс target или -1, если не найден.
    """
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


# ─────────────────────────── O(n) ───────────────────────────

def linear_search(arr, target):
    """
    Линейный поиск элемента в массиве.
    Time: O(n), Space: O(1).
    Возвращает индекс первого вхождения target или -1.
    """
    for i, val in enumerate(arr):
        if val == target:
            return i
    return -1


def array_sum(arr):
    """
    Подсчёт суммы всех элементов массива.
    Time: O(n), Space: O(1).
    """
    total = 0
    for val in arr:
        total += val
    return total


# ─────────────────────────── O(n log n) ───────────────────────────

def merge_sort(arr):
    """
    Сортировка слиянием.
    Time: O(n log n), Space: O(n).
    Возвращает новый отсортированный список, входной не изменяет.
    """
    if len(arr) <= 1:
        return list(arr)

    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return _merge(left, right)


def _merge(left, right):
    """
    Вспомогательная функция слияния двух отсортированных списков.
    Time: O(n), Space: O(n).
    """
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


# ─────────────────────────── O(n²) ───────────────────────────

def bubble_sort(arr):
    """
    Пузырьковая сортировка.
    Time: O(n²) в среднем/худшем случае, O(n) — лучший (с флагом).
    Space: O(1).
    Сортирует список на месте, возвращает его же.
    """
    a = list(arr)  # копия, чтобы не портить входные данные
    n = len(a)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:
            break
    return a


def insertion_sort(arr):
    """
    Сортировка вставками.
    Time: O(n²) в среднем/худшем случае, O(n) — лучший.
    Space: O(1).
    """
    a = list(arr)
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a


# ─────────────────────────── O(n³) ───────────────────────────

def matrix_multiply(A, B):
    """
    Наивное перемножение двух квадратных матриц n×n.
    Time: O(n³), Space: O(n²).
    A и B — списки списков одинакового размера n×n.
    """
    n = len(A)
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            s = 0
            for k in range(n):
                s += A[i][k] * B[k][j]
            C[i][j] = s
    return C


# ─────────────────────────── O(2ⁿ) ───────────────────────────

def fibonacci_recursive(n):
    """
    Рекурсивное вычисление n-го числа Фибоначчи (без мемоизации).
    Time: O(2ⁿ), Space: O(n) (глубина стека).
    Ограничение: n ≤ 30, иначе вычисление нецелесообразно долго.
    """
    if n <= 0:
        return 0
    if n == 1:
        return 1
    return fibonacci_recursive(n - 1) + fibonacci_recursive(n - 2)
