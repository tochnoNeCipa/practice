"""
СОРТИРОВКА ВСТАВКАМИ (OPTIMIZED INSERTION SORT)
-----------------------------------------------
Оптимизации:
- минимум draw()
- меньше обращений к array[]
- локальные переменные
- draw только при сдвигах

Сложность:
    Худший случай: O(n²)
    Лучший случай: O(n)
"""


def insertion_sort(array, draw=None):

    n = len(array)
    comparisons = 0

    sorted_indices = {0}

    # стартовый кадр
    if draw:
        draw(
            array,
            comparing=[],
            sorted_indices=[0],
            title="Сортировка вставками",
            step_count=0,
        )

    for i in range(1, n):

        key = array[i]
        j = i - 1

        # визуализация выбранного элемента
        if draw:
            draw(
                array,
                comparing=[i],
                sorted_indices=list(sorted_indices),
                pivot=i,
                title="Сортировка вставками — берём элемент",
                step_count=comparisons,
            )

        # сдвиги
        while j >= 0 and array[j] > key:

            comparisons += 1

            array[j + 1] = array[j]

            # draw не каждый раз
            if draw and comparisons % 20 == 0:
                draw(
                    array,
                    comparing=[j, j + 1],
                    sorted_indices=list(sorted_indices),
                    pivot=j,
                    title="Сортировка вставками → сдвиг",
                    step_count=comparisons,
                )

            j -= 1

        # финальная вставка
        array[j + 1] = key

        comparisons += 1

        sorted_indices.add(i)

        # draw после вставки
        if draw:
            draw(
                array,
                comparing=[j + 1],
                sorted_indices=list(sorted_indices),
                title="Сортировка вставками ✓ вставлено",
                step_count=comparisons,
            )

    # финальный кадр
    if draw:
        draw(
            array,
            comparing=[],
            sorted_indices=list(range(n)),
            title="Сортировка вставками ✓ готово",
            step_count=comparisons,
        )

    return comparisons