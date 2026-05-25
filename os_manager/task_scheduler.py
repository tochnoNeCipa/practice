# task_scheduler.py — Планировщик задач

import subprocess
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from logger import get_logger
from utils import confirm, print_table

log = get_logger("task_scheduler")

# Реестр задач: name -> Task
_tasks: dict = {}
_tasks_lock = threading.Lock()


@dataclass
class Task:
    """Структура задачи планировщика."""
    name: str
    command: str
    task_type: str        # once | repeat | condition
    param: float          # задержка/интервал в секундах, или порог условия
    status: str = "ожидание"
    last_run: Optional[str] = None
    next_run: Optional[str] = None
    last_stdout: str = ""
    last_stderr: str = ""
    last_returncode: Optional[int] = None
    stop_event: threading.Event = field(default_factory=threading.Event)
    thread: Optional[threading.Thread] = None


# ─── Выполнение задачи ───────────────────────────────────────────────────────

def run_task(task: Task):
    """Выполняет команду задачи через subprocess, фиксирует вывод и код возврата."""
    task.status = "выполняется"
    task.last_run = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log.info(f"Запуск задачи '{task.name}': {task.command}")
    try:
        result = subprocess.run(
            task.command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=60,
        )
        task.last_stdout = result.stdout
        task.last_stderr = result.stderr
        task.last_returncode = result.returncode
        if result.returncode != 0:
            task.status = "ошибка"
            log.error(f"Задача '{task.name}' завершилась с кодом {result.returncode}: {result.stderr[:200]}")
        else:
            task.status = "выполнена" if task.task_type in ("once", "condition") else "активна"
            log.info(f"Задача '{task.name}' выполнена успешно")
    except subprocess.TimeoutExpired:
        task.status = "таймаут"
        task.last_stderr = "Превышено время ожидания (60 сек)"
        log.error(f"Задача '{task.name}': таймаут")
    except Exception as e:
        task.status = "ошибка"
        task.last_stderr = str(e)
        log.error(f"Задача '{task.name}': {e}")


def _thread_once(task: Task):
    """Поток для задачи типа once."""
    task.next_run = datetime.fromtimestamp(time.time() + task.param).strftime("%H:%M:%S")
    task.stop_event.wait(task.param)
    if not task.stop_event.is_set():
        run_task(task)
    task.status = "завершена"
    task.next_run = "-"


def _thread_repeat(task: Task):
    """Поток для задачи типа repeat."""
    while not task.stop_event.is_set():
        task.next_run = datetime.fromtimestamp(time.time() + task.param).strftime("%H:%M:%S")
        task.stop_event.wait(task.param)
        if not task.stop_event.is_set():
            run_task(task)
    task.status = "остановлена"
    task.next_run = "-"


def _check_condition(param: float) -> bool:
    """Проверяет условие: CPU% < param."""
    try:
        import psutil
        return psutil.cpu_percent(interval=0.5) < param
    except Exception:
        return False


def _thread_condition(task: Task):
    """Поток для задачи типа condition (проверка каждые 10 сек)."""
    task.status = "ожидание условия"
    while not task.stop_event.is_set():
        task.next_run = "~10с"
        if _check_condition(task.param):
            run_task(task)
            task.status = "завершена"
            break
        task.stop_event.wait(10)
    if task.stop_event.is_set():
        task.status = "остановлена"
    task.next_run = "-"


# ─── Публичные функции ───────────────────────────────────────────────────────

def add_task(name: str, command: str, task_type: str, param: float):
    """Добавляет задачу и запускает её в фоновом потоке.

    Args:
        name: Уникальное имя задачи.
        command: Команда для выполнения (shell).
        task_type: Тип задачи: once | repeat | condition.
        param: Задержка (once), интервал (repeat) в секундах или порог CPU% (condition).
    """
    if not name.strip():
        print("  Имя задачи не может быть пустым.")
        return
    if not command.strip():
        print("  Команда не может быть пустой.")
        return
    if task_type not in ("once", "repeat", "condition"):
        print("  Неверный тип задачи. Допустимы: once, repeat, condition.")
        return
    with _tasks_lock:
        if name in _tasks:
            print(f"  Задача '{name}' уже существует.")
            return
    if task_type == "repeat" and param < 5:
        if not confirm(f"  Интервал {param}с < 5с. Продолжить?"):
            print("  Отменено.")
            return

    task = Task(name=name, command=command, task_type=task_type, param=param)

    target = {"once": _thread_once, "repeat": _thread_repeat, "condition": _thread_condition}[task_type]
    thread = threading.Thread(target=target, args=(task,), daemon=True)
    task.thread = thread

    with _tasks_lock:
        _tasks[name] = task
    thread.start()
    print(f"  ✓ Задача '{name}' добавлена и запущена.")
    log.info(f"Добавлена задача '{name}' тип={task_type} param={param}")


def list_tasks():
    """Выводит таблицу всех задач."""
    with _tasks_lock:
        tasks = list(_tasks.values())
    if not tasks:
        print("  Задач нет.")
        return
    headers = ["Имя", "Тип", "Команда", "Статус", "Следующий запуск"]
    rows = [
        [t.name, t.task_type, t.command[:30], t.status, t.next_run or "-"]
        for t in tasks
    ]
    print_table(headers, rows)
    log.info(f"Просмотр списка задач: {len(tasks)} шт.")


def delete_task(name: str):
    """Останавливает поток задачи и удаляет её из списка."""
    with _tasks_lock:
        task = _tasks.get(name)
    if not task:
        print(f"  Задача '{name}' не найдена.")
        return
    task.stop_event.set()
    if task.thread:
        task.thread.join(timeout=5)
    with _tasks_lock:
        _tasks.pop(name, None)
    print(f"  ✓ Задача '{name}' остановлена и удалена.")
    log.info(f"Удалена задача '{name}'")


def show_task_output(name: str):
    """Выводит stdout и stderr последнего запуска задачи."""
    with _tasks_lock:
        task = _tasks.get(name)
    if not task:
        print(f"  Задача '{name}' не найдена.")
        return
    print(f"\n  Задача: {name}  |  Статус: {task.status}  |  Код возврата: {task.last_returncode}")
    print(f"\n  STDOUT:")
    print(task.last_stdout if task.last_stdout else "    (пусто)")
    print(f"\n  STDERR:")
    print(task.last_stderr if task.last_stderr else "    (пусто)")


def stop_all_tasks():
    """Останавливает все задачи — вызывается при завершении программы."""
    with _tasks_lock:
        tasks = list(_tasks.values())
    for task in tasks:
        task.stop_event.set()
    for task in tasks:
        if task.thread:
            task.thread.join(timeout=3)
    log.info("Все задачи планировщика остановлены")


# ─── Меню подсистемы ─────────────────────────────────────────────────────────

def run():
    """Точка входа — меню планировщика задач."""
    while True:
        print("\n" + "█" * 55)
        print("   ПЛАНИРОВЩИК ЗАДАЧ")
        print("█" * 55)
        print("  1. Список задач")
        print("  2. Добавить задачу (one-shot)")
        print("  3. Добавить задачу (повторяющаяся)")
        print("  4. Добавить задачу (по условию CPU)")
        print("  5. Вывод последнего запуска")
        print("  6. Удалить задачу")
        print("  0. Назад")
        print()
        choice = input("  Выбор: ").strip()

        if choice == "0":
            break
        elif choice == "1":
            list_tasks()
        elif choice in ("2", "3", "4"):
            name = input("  Имя задачи: ").strip()
            cmd = input("  Команда: ").strip()
            if choice == "2":
                p = input("  Задержка (сек) [5]: ").strip()
                add_task(name, cmd, "once", float(p) if p else 5)
            elif choice == "3":
                p = input("  Интервал (сек) [10]: ").strip()
                add_task(name, cmd, "repeat", float(p) if p else 10)
            elif choice == "4":
                p = input("  Порог CPU% (запустить когда CPU < X%) [30]: ").strip()
                add_task(name, cmd, "condition", float(p) if p else 30)
        elif choice == "5":
            name = input("  Имя задачи: ").strip()
            if name:
                show_task_output(name)
        elif choice == "6":
            name = input("  Имя задачи: ").strip()
            if name:
                delete_task(name)
        else:
            print("  Неверный выбор.")

        if choice != "0":
            input("\n  [Enter] — продолжить...")
