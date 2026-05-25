"""
Сортировка пузырьком (Bubble Sort)
-----------------------------------
Оптимизированная версия.

Улучшения:
- early exit (если массив уже отсортирован)
- last swap optimization
- сокращение числа draw()
- меньше лишних операций

Сложность:
    Худший случай: O(n²)
    Лучший случай: O(n)
"""


def bubble_sort(array, draw=None):
    """
    Оптимизированная сортировка пузырьком
    с визуализацией.

    Параметры:
        array — список для сортировки
        draw  — функция визуализации

    Возвращает:
        comparisons — количество сравнений
    """

    n = len(array)
    comparisons = 0

    # индексы уже отсортированных элементов
    sorted_indices = set()

    while n > 1:

        # последняя позиция обмена
        last_swap = 0

        for j in range(n - 1):

            comparisons += 1

            # сравнение элементов
            if array[j] > array[j + 1]:

                # обмен
                array[j], array[j + 1] = array[j + 1], array[j]

                last_swap = j + 1

                # рисуем ТОЛЬКО при перестановке
                # и не каждый раз
                if draw and comparisons % 20 == 0:
                    draw(
                        array,
                        comparing=[j, j + 1],
                        sorted_indices=list(sorted_indices),
                        title="Сортировка пузырьком ↕",
                        step_count=comparisons,
                    )

        # если обменов не было — массив отсортирован
        if last_swap == 0:
            break

        # всё после last_swap уже отсортировано
        for k in range(last_swap, n):
            sorted_indices.add(k)

        # уменьшаем рабочую область
        n = last_swap

        # обновление кадра после прохода
        if draw:
            draw(
                array,
                comparing=[],
                sorted_indices=list(sorted_indices),
                title="Сортировка пузырьком",
                step_count=comparisons,
            )

    # финальная отрисовка
    if draw:
        draw(
            array,
            comparing=[],
            sorted_indices=list(range(len(array))),
            title="Сортировка пузырьком ✓ готово",
            step_count=comparisons,
        )

    return comparisons