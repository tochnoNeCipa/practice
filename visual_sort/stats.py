

import matplotlib.pyplot as plt


def print_table(results: dict, n: int) -> None:
    """
    Выводит сравнительную таблицу в консоль.

    Параметры:
        results — словарь вида {"Пузырёк": 190, "Выбор": 190, "Вставки": 97}
        n       — размер массива
    """
    sep = "=" * 52
    line = "-" * 52
    print(f"\n{sep}")
    print(f"  Сравнение алгоритмов (N = {n})")
    print(sep)
    print(f"  {'Алгоритм':<22} {'Шагов (сравнений)':>18}")
    print(line)
    for name, steps in results.items():
        print(f"  {name:<22} {steps:>18}")
    print(sep)
    winner = min(results, key=results.get)
    print(f"  Победитель по шагам: {winner}")
    print(f"{sep}\n")


def plot_comparison(results: dict, n: int) -> None:
    """
    Рисует столбчатую диаграмму сравнения трёх алгоритмов.

    Параметры:
        results — словарь {"Пузырёк": 190, ...}
        n       — размер массива
    """
    names = list(results.keys())
    steps = list(results.values())
    colors = ["#378ADD", "#E24B4A", "#639922"]

    fig, ax = plt.subplots(figsize=(7, 4))
    fig.patch.set_facecolor("#1e1e2e")
    ax.set_facecolor("#1e1e2e")

    bars = ax.bar(names, steps, color=colors[:len(names)],
                  edgecolor="#1e1e2e", linewidth=0.8, width=0.5)

    for bar, val in zip(bars, steps):
        ax.text(bar.get_x() + bar.get_width() / 2,
                bar.get_height() + max(steps) * 0.01,
                str(val),
                ha="center", va="bottom",
                fontsize=12, color="#cdd6f4", fontweight="bold")

    winner = min(results, key=results.get)
    ax.set_title(f"Сравнение алгоритмов  (N = {n})  |  победитель: {winner}",
                 color="#cdd6f4", fontsize=12)
    ax.set_ylabel("Сравнений", color="#cdd6f4")
    ax.tick_params(colors="#cdd6f4")
    for spine in ax.spines.values():
        spine.set_color("#45475a")
    ax.set_facecolor("#1e1e2e")
    ax.yaxis.label.set_color("#cdd6f4")

    plt.tight_layout()
    plt.show()