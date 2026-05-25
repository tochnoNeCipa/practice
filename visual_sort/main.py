"""
main.py — точка входа программы «Визуальная сортировка».

Что делает:
  1. Запрашивает у пользователя N и выбор алгоритма.
  2. Генерирует случайный массив.
  3. Запускает анимированную сортировку.
  4. Выводит статистику.
"""

import random
import copy

from visualizer import draw, init_window, wait_for_close
from algorithms.bubble    import bubble_sort
from algorithms.selection import selection_sort
from algorithms.insertion import insertion_sort
from stats import print_table, plot_comparison

ALGORITHMS = {
    "1": ("Пузырёк",  bubble_sort),
    "2": ("Выбор",    selection_sort),
    "3": ("Вставки",  insertion_sort),
    "4": ("Все три",  None),
}


def get_n() -> int:
    """Валидированный ввод размера массива."""
    while True:
        raw = input("Введите количество элементов N (от 2 до 100): ").strip()
        try:
            n = int(raw)
        except ValueError:
            print("  Ошибка: введите целое число.")
            continue
        if n < 2:
            print("  Ошибка: N должно быть не менее 2.")
        elif n > 100:
            print("  Ошибка: N должно быть не более 100.")
        else:
            return n


def get_algo() -> str:
    """Валидированный выбор алгоритма."""
    print("\nВыберите алгоритм:")
    for key, (name, _) in ALGORITHMS.items():
        print(f"  {key} — {name}")
    while True:
        choice = input("Ваш выбор (1–4): ").strip()
        if choice in ALGORITHMS:
            return choice
        print("  Ошибка: введите число от 1 до 4.")





def main():
    print("=" * 52)
    print("   Визуальная сортировка — учебный проект")
    print("=" * 52)

    n = get_n()
    choice = get_algo()
    

    # исходный массив: одинаковый для всех алгоритмов
    original = [random.randint(1, 100) for _ in range(n)]
    print(f"\nИсходный массив ({n} элементов): {original}")

    init_window()

    stats = {}

    if choice == "4":
        # --- запустить все три по очереди ---
        for key in ("1", "2", "3"):
            name, func = ALGORITHMS[key]
            arr = copy.copy(original)
            print(f"\n▶ {name}...")
            steps = func(arr, draw)
            stats[name] = steps
            print(f"  {name}: {steps} сравнений.")
    else:
        name, func = ALGORITHMS[choice]
        arr = copy.copy(original)
        print(f"\n▶ {name}...")
        steps = func(arr, draw)
        stats[name] = steps
        print(f"  {name}: {steps} сравнений.")

    # --- статистика ---
    print_table(stats, n)
    if len(stats) > 1:
        plot_comparison(stats, n)

    wait_for_close()


if __name__ == "__main__":
    main()