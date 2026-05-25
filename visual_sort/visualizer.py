import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

COLOR_DEFAULT  = "#378ADD"   # синий   — обычный элемент
COLOR_COMPARE  = "#E24B4A"   # красный — сравниваемые
COLOR_SORTED   = "#639922"   # зелёный — на своём месте
COLOR_PIVOT    = "#BA7517"   # янтарный — текущий минимум / вставляемый

fig, ax = plt.subplots(figsize=(12, 5))
fig.patch.set_facecolor("#1e1e2e")
ax.set_facecolor("#1e1e2e")


def draw(array, comparing=None, sorted_indices=None, pivot=None,
         title="", step_count=0, delay=0.01):
    """
    Отрисовывает текущее состояние массива в виде столбчатой диаграммы.

    Параметры:
        array          — текущее состояние массива
        comparing      — список индексов, которые сравниваются (красный)
        sorted_indices — список индексов, стоящих на месте (зелёный)
        pivot          — индекс текущего минимума / вставляемого (янтарный)
        title          — название алгоритма
        step_count     — номер шага
        delay          — задержка между кадрами в секундах
    """
    if comparing is None:
        comparing = []
    if sorted_indices is None:
        sorted_indices = []

    ax.cla()
    ax.set_facecolor("#1e1e2e")

    n = len(array)
    colors = []
    for i in range(n):
        if i in sorted_indices:
            colors.append(COLOR_SORTED)
        elif pivot is not None and i == pivot:
            colors.append(COLOR_PIVOT)
        elif i in comparing:
            colors.append(COLOR_COMPARE)
        else:
            colors.append(COLOR_DEFAULT)

    bars = ax.bar(range(n), array, color=colors, edgecolor="#1e1e2e", linewidth=0.5)

    # подписи значений (только при малом N)
    if n <= 25:
        for bar, val in zip(bars, array):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.5,
                str(val),
                ha="center", va="bottom",
                fontsize=max(6, 11 - n // 5),
                color="#cdd6f4"
            )

    ax.set_xlim(-0.5, n - 0.5)
    ax.set_ylim(0, max(array) * 1.15)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)

    # легенда
    legend = [
        mpatches.Patch(color=COLOR_DEFAULT, label="обычный"),
        mpatches.Patch(color=COLOR_COMPARE, label="сравниваются"),
        mpatches.Patch(color=COLOR_PIVOT,   label="минимум / вставляемый"),
        mpatches.Patch(color=COLOR_SORTED,  label="на месте"),
    ]
    ax.legend(handles=legend, loc="upper right", fontsize=8,
              facecolor="#313244", edgecolor="none", labelcolor="#cdd6f4")

    fig.suptitle(f"{title}   |   шаг {step_count}",
                 color="#cdd6f4", fontsize=13, fontweight="bold")

    plt.tight_layout()
    plt.pause(delay)


def init_window():
    plt.ion()
    plt.show()


def wait_for_close():
    plt.ioff()
    plt.show()