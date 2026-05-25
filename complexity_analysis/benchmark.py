"""
Статистически надёжный замер времени выполнения алгоритмов.
Для каждого размера n — не менее 7 повторов, результат — медиана.
Результаты сохраняются в CSV для повторного использования.
"""

import csv
import os
import statistics
import time
from pathlib import Path

from tqdm import tqdm

import algorithms as alg
import data_gen as dg

CSV_DIR = Path("results")
CSV_DIR.mkdir(exist_ok=True)

REPEATS = 7  # количество повторов замера для медианы


# ─────────────── Утилита замера ───────────────

def measure(func, *args, repeats: int = REPEATS) -> float:
    """
    Запускает func(*args) `repeats` раз и возвращает медиану времени (секунды).
    Медиана устойчивее к выбросам, чем среднее.
    """
    times = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        func(*args)
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def save_csv(filename: str, fieldnames: list, rows: list):
    """Сохраняет список словарей в CSV-файл."""
    path = CSV_DIR / filename
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"  ✓ Сохранено: {path}")


# ─────────────── Бенчмарки по группам ───────────────

def bench_linear_algorithms() -> list:
    """
    O(n): linear_search, array_sum
    O(log n): binary_search (на отсортированном)
    O(1): constant_access
    Используются SIZES_LINEAR.
    """
    rows = []
    sizes = dg.SIZES_LINEAR
    print("\n[1/5] Линейные алгоритмы и O(1), O(log n)...")
    for n in tqdm(sizes, desc="  sizes"):
        arr = dg.random_array(n)
        arr_sorted = dg.sorted_array(n)
        target_found = arr[n // 2]       # элемент, который точно есть
        target_missing = n * 10 + 1      # элемент, которого точно нет

        rows.append({
            "n": n,
            "constant_access":    measure(alg.constant_access, arr),
            "binary_search":      measure(alg.binary_search, arr_sorted, target_found),
            "linear_search":      measure(alg.linear_search, arr, target_missing),
            "array_sum":          measure(alg.array_sum, arr),
        })
    save_csv("linear.csv", ["n", "constant_access", "binary_search",
                             "linear_search", "array_sum"], rows)
    return rows


def bench_sorting() -> list:
    """
    O(n log n): merge_sort
    O(n²): bubble_sort, insertion_sort
    Профили: random / sorted / reverse.
    Используются SIZES_MAIN (bubble sort очень медленный на больших n).
    """
    rows = []
    sizes = dg.SIZES_MAIN
    print("\n[2/5] Сортировки (merge / bubble / insertion)...")
    for n in tqdm(sizes, desc="  sizes"):
        profiles = dg.get_profiles(n)
        row = {"n": n}
        for profile_name, arr in profiles.items():
            row[f"merge_sort_{profile_name}"]     = measure(alg.merge_sort, arr)
            row[f"bubble_sort_{profile_name}"]    = measure(alg.bubble_sort, arr)
            row[f"insertion_sort_{profile_name}"] = measure(alg.insertion_sort, arr)
        rows.append(row)

    fieldnames = ["n"]
    for p in ("random", "sorted", "reverse"):
        for algo in ("merge_sort", "bubble_sort", "insertion_sort"):
            fieldnames.append(f"{algo}_{p}")
    save_csv("sorting.csv", fieldnames, rows)
    return rows


def bench_matrix() -> list:
    """
    O(n³): matrix_multiply
    Тепловая карта: размеры матриц из SIZES_MATRIX.
    """
    rows = []
    sizes = dg.SIZES_MATRIX
    print("\n[3/5] Перемножение матриц O(n³)...")
    for n in tqdm(sizes, desc="  sizes"):
        A = dg.random_matrix(n)
        B = dg.random_matrix(n)
        t = measure(alg.matrix_multiply, A, B)
        rows.append({"n": n, "matrix_multiply": t})
    save_csv("matrix.csv", ["n", "matrix_multiply"], rows)
    return rows


def bench_fibonacci() -> list:
    """
    O(2ⁿ): fibonacci_recursive
    n от 5 до 30 (больше нецелесообразно).
    """
    rows = []
    sizes = dg.SIZES_EXP
    print("\n[4/5] Рекурсивный Фибоначчи O(2ⁿ)...")
    for n in tqdm(sizes, desc="  n"):
        t = measure(alg.fibonacci_recursive, n, repeats=3)  # меньше повторов: дорого
        rows.append({"n": n, "fibonacci": t})
    save_csv("fibonacci.csv", ["n", "fibonacci"], rows)
    return rows


def bench_merge_sort_large() -> list:
    """
    Дополнительный замер merge_sort на больших n (50k, 100k) — только random-профиль.
    """
    rows = []
    sizes = dg.SIZES_LARGE
    print("\n[5/5] Merge sort на больших n...")
    for n in tqdm(sizes, desc="  sizes"):
        arr = dg.random_array(n)
        t = measure(alg.merge_sort, arr)
        rows.append({"n": n, "merge_sort_random": t})
    save_csv("merge_large.csv", ["n", "merge_sort_random"], rows)
    return rows


def run_all() -> dict:
    """Запускает все бенчмарки и возвращает словарь с результатами."""
    print("=" * 60)
    print("  ЗАПУСК БЕНЧМАРКОВ")
    print("=" * 60)
    results = {
        "linear":    bench_linear_algorithms(),
        "sorting":   bench_sorting(),
        "matrix":    bench_matrix(),
        "fibonacci": bench_fibonacci(),
        "merge_large": bench_merge_sort_large(),
    }
    print("\n✓ Все бенчмарки завершены. Результаты в папке ./results/")
    return results


if __name__ == "__main__":
    run_all()
