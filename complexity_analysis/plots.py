"""
Построение четырёх обязательных графиков по результатам бенчмарков.
Каждый график сохраняется в папку plots/ с dpi=150.
"""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
from scipy.optimize import curve_fit

PLOTS_DIR = Path("plots")
PLOTS_DIR.mkdir(exist_ok=True)

# ─────────────── Стиль ───────────────
STYLE = {
    "figure.facecolor": "#0f1117",
    "axes.facecolor":   "#1a1d27",
    "axes.edgecolor":   "#3a3d4d",
    "axes.labelcolor":  "#c8cad4",
    "text.color":       "#c8cad4",
    "xtick.color":      "#8890a0",
    "ytick.color":      "#8890a0",
    "grid.color":       "#2a2d3a",
    "grid.linestyle":   "--",
    "grid.alpha":       0.6,
    "legend.facecolor": "#1a1d27",
    "legend.edgecolor": "#3a3d4d",
    "font.family":      "monospace",
}

PALETTE = [
    "#4fc3f7", "#81c784", "#ff8a65", "#ba68c8",
    "#fff176", "#f48fb1", "#80cbc4", "#ffb74d",
]


def _apply_style():
    plt.rcParams.update(STYLE)


# ─────────────── Чтение CSV ───────────────

def _read_csv(filename: str) -> dict:
    """Читает CSV из папки results/, возвращает словарь {column: [values]}."""
    path = Path("results") / filename
    result = {}
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            for key, val in row.items():
                result.setdefault(key, []).append(float(val))
    return result


# ─────────────── Подгонка степенной кривой ───────────────

def fit_power(ns: list, ts: list):
    """
    Подгоняет зависимость t = a * n^k методом МНК в лог-пространстве.
    Возвращает (a, k).
    """
    log_n = np.log(np.array(ns, dtype=float))
    log_t = np.log(np.array(ts, dtype=float))
    k, log_a = np.polyfit(log_n, log_t, 1)
    a = np.exp(log_a)
    return a, k


def fit_exp(ns: list, ts: list):
    """
    Подгоняет t = a * b^n (экспоненциальный рост).
    Возвращает (a, b).
    """
    def model(n, a, b):
        return a * b ** n

    ns_arr = np.array(ns, dtype=float)
    ts_arr = np.array(ts, dtype=float)
    popt, _ = curve_fit(model, ns_arr, ts_arr, p0=[1e-9, 2.0], maxfev=5000)
    return popt[0], popt[1]


# ─────────────── График 1: линейная шкала, все алгоритмы ───────────────

def plot_all_linear():
    """
    График 1 — линейная шкала: время vs n для всех алгоритмов.
    """
    _apply_style()
    lin = _read_csv("linear.csv")
    srt = _read_csv("sorting.csv")
    mat = _read_csv("matrix.csv")
    fib = _read_csv("fibonacci.csv")

    fig, ax = plt.subplots(figsize=(13, 7))
    fig.suptitle("График 1 — Время выполнения (линейная шкала)", fontsize=14,
                 color="#e0e3f0", fontweight="bold", y=0.98)

    # O(1) и O(log n) практически не видны, но добавим
    ax.plot(lin["n"], lin["constant_access"], "o-", color=PALETTE[0],
            label="O(1) constant_access", linewidth=1.5, markersize=4)
    ax.plot(lin["n"], lin["binary_search"], "s-", color=PALETTE[1],
            label="O(log n) binary_search", linewidth=1.5, markersize=4)
    ax.plot(lin["n"], lin["linear_search"], "^-", color=PALETTE[2],
            label="O(n) linear_search", linewidth=1.5, markersize=4)
    ax.plot(lin["n"], lin["array_sum"], "D-", color=PALETTE[3],
            label="O(n) array_sum", linewidth=1.5, markersize=4)

    # Merge sort (только random, SIZES_MAIN)
    ax.plot(srt["n"], srt["merge_sort_random"], "P-", color=PALETTE[4],
            label="O(n log n) merge_sort", linewidth=2, markersize=5)

    # Bubble sort (только random, SIZES_MAIN)
    ax.plot(srt["n"], srt["bubble_sort_random"], "X-", color=PALETTE[5],
            label="O(n²) bubble_sort", linewidth=2, markersize=5)

    # Matrix multiply
    ax.plot(mat["n"], mat["matrix_multiply"], "h-", color=PALETTE[6],
            label="O(n³) matrix_multiply", linewidth=2, markersize=5)

    # Fibonacci (x-axis = аргумент функции, не размер массива)
    ax_fib = ax.twinx()
    ax_fib.plot(fib["n"], fib["fibonacci"], "*--", color=PALETTE[7],
                label="O(2ⁿ) fibonacci", linewidth=1.5, markersize=6)
    ax_fib.set_ylabel("Время фибоначчи (с)", color=PALETTE[7], fontsize=10)
    ax_fib.tick_params(axis="y", labelcolor=PALETTE[7])
    ax_fib.set_facecolor("none")

    ax.set_xlabel("Размер входа n", fontsize=11)
    ax.set_ylabel("Время выполнения (с)", fontsize=11)
    ax.grid(True)
    ax.legend(loc="upper left", fontsize=8.5)
    ax_fib.legend(loc="upper right", fontsize=8.5)

    fig.tight_layout()
    path = PLOTS_DIR / "plot1_linear_scale.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  ✓ Сохранён: {path}")


# ─────────────── График 2: log–log шкала ───────────────

def plot_loglog():
    """
    График 2 — log–log: степенные алгоритмы выглядят как прямые.
    Наклон прямой = показатель степени k.
    O(2ⁿ) исключён (не степенная зависимость).
    """
    _apply_style()
    lin = _read_csv("linear.csv")
    srt = _read_csv("sorting.csv")
    mat = _read_csv("matrix.csv")

    fig, ax = plt.subplots(figsize=(12, 7))
    fig.suptitle("График 2 — Log–Log шкала (наклон = показатель степени k)",
                 fontsize=14, color="#e0e3f0", fontweight="bold")

    series = [
        (lin["n"], lin["binary_search"],       PALETTE[1], "O(log n) binary_search"),
        (lin["n"], lin["linear_search"],        PALETTE[2], "O(n) linear_search"),
        (lin["n"], lin["array_sum"],            PALETTE[3], "O(n) array_sum"),
        (srt["n"], srt["merge_sort_random"],    PALETTE[4], "O(n log n) merge_sort"),
        (srt["n"], srt["bubble_sort_random"],   PALETTE[5], "O(n²) bubble_sort"),
        (mat["n"], mat["matrix_multiply"],      PALETTE[6], "O(n³) matrix_multiply"),
    ]

    for ns, ts, color, label in series:
        ax.loglog(ns, ts, "o-", color=color, label=label,
                  linewidth=2, markersize=5, alpha=0.9)

        # Добавляем подогнанную прямую (пунктир)
        a, k = fit_power(ns, ts)
        ns_arr = np.array(ns, dtype=float)
        ns_fit = np.linspace(ns_arr.min(), ns_arr.max(), 200)
        ax.loglog(ns_fit, a * ns_fit ** k, "--", color=color,
                  linewidth=1, alpha=0.5)

    ax.set_xlabel("Размер входа n (log)", fontsize=11)
    ax.set_ylabel("Время выполнения (с, log)", fontsize=11)
    ax.grid(True, which="both")
    ax.legend(fontsize=9)
    ax.xaxis.set_major_formatter(ticker.ScalarFormatter())
    ax.yaxis.set_major_formatter(ticker.ScalarFormatter())

    fig.tight_layout()
    path = PLOTS_DIR / "plot2_loglog.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  ✓ Сохранён: {path}")


# ─────────────── График 3: лучший/средний/худший случай ───────────────

def plot_best_avg_worst():
    """
    График 3 — сравнение профилей для bubble sort и merge sort.
    """
    _apply_style()
    srt = _read_csv("sorting.csv")
    ns = srt["n"]

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle(
        "График 3 — Лучший / Средний / Худший случай",
        fontsize=14, color="#e0e3f0", fontweight="bold"
    )

    profiles = {
        "sorted":  ("Лучший (sorted)",  "#81c784", "o-"),
        "random":  ("Средний (random)", "#4fc3f7", "s-"),
        "reverse": ("Худший (reverse)", "#ff8a65", "^-"),
    }

    for ax, algo, title in zip(axes, ["bubble_sort", "merge_sort"],
                                ["Bubble Sort  O(n²)", "Merge Sort  O(n log n)"]):
        for profile, (label, color, marker) in profiles.items():
            key = f"{algo}_{profile}"
            ax.plot(ns, srt[key], marker, color=color, label=label,
                    linewidth=2, markersize=5)
        ax.set_title(title, color="#e0e3f0", fontsize=12)
        ax.set_xlabel("Размер входа n", fontsize=10)
        ax.set_ylabel("Время (с)", fontsize=10)
        ax.grid(True)
        ax.legend(fontsize=9)

    fig.tight_layout()
    path = PLOTS_DIR / "plot3_profiles.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  ✓ Сохранён: {path}")


# ─────────────── График 4: тепловая карта матричного умножения ───────────────

def plot_matrix_heatmap():
    """
    График 4 — тепловая карта времён matrix_multiply по размерам матриц.
    """
    _apply_style()
    mat = _read_csv("matrix.csv")
    ns = [int(n) for n in mat["n"]]
    ts = mat["matrix_multiply"]

    # Формируем 2D-матрицу (размеры x размеры) для тепловой карты.
    # Каждая ячейка [i,j] показывает время для max(ns[i], ns[j]).
    # Для простоты — диагональная матрица (n_i x n_i, т.к. матрицы квадратные).
    data = np.array(ts).reshape(1, len(ts))

    fig, ax = plt.subplots(figsize=(12, 3))
    fig.suptitle("График 4 — Тепловая карта: matrix_multiply (время, с)",
                 fontsize=14, color="#e0e3f0", fontweight="bold")

    im = ax.imshow(data, aspect="auto", cmap="plasma", interpolation="nearest")
    ax.set_xticks(range(len(ns)))
    ax.set_xticklabels([f"{n}×{n}" for n in ns], rotation=30, ha="right", fontsize=9)
    ax.set_yticks([])
    ax.set_xlabel("Размер матрицы n×n", fontsize=11)

    cbar = fig.colorbar(im, ax=ax, orientation="vertical", pad=0.02)
    cbar.set_label("Время (с)", color="#c8cad4", fontsize=10)
    cbar.ax.yaxis.set_tick_params(color="#c8cad4")
    plt.setp(cbar.ax.yaxis.get_ticklabels(), color="#c8cad4")

    # Подписываем значения в ячейках
    for j, t in enumerate(ts):
        ax.text(j, 0, f"{t:.4f}", ha="center", va="center",
                color="white" if t < max(ts) * 0.6 else "black",
                fontsize=7, fontweight="bold")

    fig.tight_layout()
    path = PLOTS_DIR / "plot4_heatmap.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  ✓ Сохранён: {path}")


# ─────────────── График 5: полулогарифмический (O(2ⁿ)) ───────────────

def plot_fibonacci_semilogy():
    """
    Полулогарифмический график для O(2ⁿ).
    Экспоненциальный рост → прямая на semilogy.
    """
    _apply_style()
    fib = _read_csv("fibonacci.csv")
    ns = fib["n"]
    ts = fib["fibonacci"]

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.suptitle("График 5 — O(2ⁿ) Фибоначчи: полулогарифмический масштаб",
                 fontsize=14, color="#e0e3f0", fontweight="bold")

    ax.semilogy(ns, ts, "o-", color=PALETTE[7], linewidth=2,
                markersize=6, label="fibonacci_recursive")

    # Подогнанная экспоненциальная кривая
    try:
        a, b = fit_exp(ns, ts)
        ns_fit = np.linspace(min(ns), max(ns), 300)
        ax.semilogy(ns_fit, a * b ** ns_fit, "--", color="#fff176",
                    linewidth=1.5, alpha=0.7,
                    label=f"Подгонка: a·{b:.4f}ⁿ  (b≈{b:.3f})")
    except Exception:
        pass

    ax.set_xlabel("n (аргумент фибоначчи)", fontsize=11)
    ax.set_ylabel("Время (с, log)", fontsize=11)
    ax.grid(True, which="both")
    ax.legend(fontsize=10)

    fig.tight_layout()
    path = PLOTS_DIR / "plot5_fibonacci_semilogy.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  ✓ Сохранён: {path}")


# ─────────────── Итоговая таблица с эмпирическими показателями ───────────────

def print_empirical_table():
    """
    Вычисляет эмпирический показатель степени k для каждого алгоритма
    и выводит итоговую таблицу.
    """
    lin = _read_csv("linear.csv")
    srt = _read_csv("sorting.csv")
    mat = _read_csv("matrix.csv")

    algorithms = [
        ("linear_search",  1.0, lin["n"],   lin["linear_search"]),
        ("array_sum",      1.0, lin["n"],   lin["array_sum"]),
        ("binary_search",  0.0, lin["n"],   lin["binary_search"]),  # log n ~ n^0
        ("merge_sort",     1.0, srt["n"],   srt["merge_sort_random"]),   # n log n ~ n^1.X
        ("bubble_sort",    2.0, srt["n"],   srt["bubble_sort_random"]),
        ("matrix_multiply",3.0, mat["n"],   mat["matrix_multiply"]),
    ]

    print("\n" + "=" * 75)
    print(f"{'Алгоритм':<22} {'Теория':>8} {'Эмпирика k':>11} {'Отклонение':>12} {'Оценка':>8}")
    print("=" * 75)

    for name, k_theory, ns, ts in algorithms:
        _, k_emp = fit_power(ns, ts)
        diff = abs(k_emp - k_theory) if k_theory > 0 else abs(k_emp)
        rating = "✓ хорошо" if diff < 0.20 else "✗ плохо"
        print(f"{name:<22} {k_theory:>8.1f} {k_emp:>11.3f} {diff:>12.3f} {rating:>8}")

    print("=" * 75)
    print("Оценка «хорошо» если |k_empirical − k_theory| < 0.20\n")


def run_all():
    """Запускает построение всех графиков."""
    print("\n" + "=" * 60)
    print("  ПОСТРОЕНИЕ ГРАФИКОВ")
    print("=" * 60)
    plot_all_linear()
    plot_loglog()
    plot_best_avg_worst()
    plot_matrix_heatmap()
    plot_fibonacci_semilogy()
    print_empirical_table()
    print(f"\n✓ Все графики сохранены в папку ./plots/")


if __name__ == "__main__":
    run_all()
