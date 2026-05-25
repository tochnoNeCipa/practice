"""
СОРТИРОВКА ВЫБОРОМ (OPTIMIZED SELECTION SORT)
---------------------------------------------
Оптимизации:
- draw() не вызывается на каждом сравнении
- отрисовка только при изменении минимума
- минимум лишних операций

Сложность:
    O(n²)
"""


def selection_sort(array, draw=None):

    n = len(array)
    comparisons = 0
    sorted_indices = set()

    for i in range(n - 1):

        min_idx = i

        # поиск минимума
        for j in range(i + 1, n):

            comparisons += 1

            if array[j] < array[min_idx]:

                min_idx = j

                # редкая визуализация
                if draw and comparisons % 20 == 0:
                    draw(
                        array,
                        comparing=[j],
                        sorted_indices=list(sorted_indices),
                        pivot=min_idx,
                        title="Сортировка выбором — поиск минимума",
                        step_count=comparisons,
                    )

        # обмен только если нужен
        if min_idx != i:

            array[i], array[min_idx] = array[min_idx], array[i]

            if draw:
                draw(
                    array,
                    comparing=[i, min_idx],
                    sorted_indices=list(sorted_indices),
                    title="Сортировка выбором ↕ перестановка",
                    step_count=comparisons,
                )

        sorted_indices.add(i)

        # draw только после прохода
        if draw:
            draw(
                array,
                comparing=[],
                sorted_indices=list(sorted_indices),
                title="Сортировка выбором",
                step_count=comparisons,
            )

    # финальная отрисовка
    if draw:
        draw(
            array,
            comparing=[],
            sorted_indices=list(range(n)),
            title="Сортировка выбором ✓ готово",
            step_count=comparisons,
        )

    return comparisons