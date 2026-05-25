#!/usr/bin/env python3
# main.py — Главное меню OS Manager

import sys
import os

# Добавляем текущую директорию в путь поиска модулей
sys.path.insert(0, os.path.dirname(__file__))

import file_manager
import logger
import process_manager
import resource_monitor
import system_info
import task_scheduler

MENU_ITEMS = [
    ("Информация о системе",    system_info.run),
    ("Менеджер процессов",      process_manager.run),
    ("Менеджер файлов",         file_manager.run),
    ("Монитор ресурсов",        resource_monitor.run),
    ("Планировщик задач",       task_scheduler.run),
    ("Просмотр логов",          logger.run),
]

BANNER = r"""
  ╔═══════════════════════════════════════════╗
  ║          OS MANAGER  v1.0                 ║
  ║      Мониторинг и управление ОС           ║
  ╚═══════════════════════════════════════════╝
"""


def print_menu():
    print(BANNER)
    for i, (title, _) in enumerate(MENU_ITEMS, start=1):
        print(f"  {i}. {title}")
    print("  0. Выход")
    print()


def main():
    while True:
        print_menu()
        raw = input("  Выберите пункт меню: ").strip()

        if raw == "0":
            print("\n  До свидания!\n")
            sys.exit(0)

        if not raw.isdigit():
            print("  ⚠ Введите число от 0 до", len(MENU_ITEMS))
            continue

        choice = int(raw)
        if 1 <= choice <= len(MENU_ITEMS):
            print()
            try:
                MENU_ITEMS[choice - 1][1]()
            except KeyboardInterrupt:
                print("\n  Прервано.")
        else:
            print(f"  ⚠ Неверный выбор. Допустимый диапазон: 0–{len(MENU_ITEMS)}")


if __name__ == "__main__":
    main()
