"""
main.py — точка входа проекта «Анализ вычислительной сложности».

Запуск:
    python main.py            # полный прогон (бенчмарк + графики)
    python main.py --plots    # только графики (если CSV уже есть)
    python main.py --bench    # только бенчмарк
"""

import argparse
import sys
from pathlib import Path


def check_deps():
    """Проверяет наличие необходимых пакетов."""
    missing = []
    for pkg in ("matplotlib", "numpy", "tqdm", "scipy"):
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)
    if missing:
        print(f"[!] Отсутствуют пакеты: {', '.join(missing)}")
        print("    Установите: pip install " + " ".join(missing))
        sys.exit(1)


def main():
    check_deps()

    parser = argparse.ArgumentParser(
        description="Анализ вычислительной сложности алгоритмов"
    )
    parser.add_argument("--bench",  action="store_true", help="Только бенчмарк")
    parser.add_argument("--plots",  action="store_true", help="Только графики")
    args = parser.parse_args()

    run_bench = not args.plots   # по умолчанию — запускаем бенчмарк
    run_plots = not args.bench   # по умолчанию — строим графики

    if run_bench:
        import benchmark
        benchmark.run_all()

    if run_plots:
        # Проверяем, есть ли CSV-файлы
        required = ["linear.csv", "sorting.csv", "matrix.csv", "fibonacci.csv"]
        missing_csv = [f for f in required if not (Path("results") / f).exists()]
        if missing_csv:
            print(f"\n[!] Не найдены CSV-файлы: {missing_csv}")
            print("    Сначала запустите бенчмарк: python main.py --bench")
            sys.exit(1)

        import plots
        plots.run_all()

    print("\n✓ Готово! Графики в ./plots/, данные в ./results/")


if __name__ == "__main__":
    main()
