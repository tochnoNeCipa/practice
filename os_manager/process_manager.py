# process_manager.py — Менеджер процессов

import os
import platform
import signal
import time

import psutil

from logger import get_logger
from utils import confirm, format_bytes, print_table

log = get_logger("process_manager")

SELF_PID = os.getpid()


# ─── Часть А: Список процессов ───────────────────────────────────────────────

def list_processes(sort_by="cpu", filter_user=None, min_cpu=None, min_ram=None):
    """Получает и отображает список процессов с фильтрацией и сортировкой."""
    procs = []
    for proc in psutil.process_iter(
        ["pid", "name", "status", "cpu_percent", "memory_info", "username", "create_time"]
    ):
        try:
            info = proc.info
            ram_mb = info["memory_info"].rss / 1024 / 1024 if info["memory_info"] else 0
            cpu = info["cpu_percent"] or 0.0
            user = info["username"] or ""
            create_time = info["create_time"] or 0

            if filter_user and filter_user.lower() not in user.lower():
                continue
            if min_cpu is not None and cpu < min_cpu:
                continue
            if min_ram is not None and ram_mb < min_ram:
                continue

            procs.append({
                "pid": info["pid"],
                "name": (info["name"] or "")[:25],
                "status": info["status"],
                "cpu": cpu,
                "ram_mb": ram_mb,
                "user": user[:20],
                "started": time.strftime("%H:%M:%S", time.localtime(create_time)),
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    sort_map = {
        "cpu": lambda p: p["cpu"],
        "ram": lambda p: p["ram_mb"],
        "pid": lambda p: p["pid"],
        "name": lambda p: p["name"],
    }
    procs.sort(key=sort_map.get(sort_by, sort_map["cpu"]), reverse=(sort_by in ("cpu", "ram")))

    headers = ["PID", "Имя", "Статус", "CPU%", "RAM (MB)", "Пользователь", "Запущен"]
    rows = [
        [
            p["pid"], p["name"], p["status"],
            f"{p['cpu']:.1f}", f"{p['ram_mb']:.1f}",
            p["user"], p["started"],
        ]
        for p in procs
    ]
    print(f"\n  Процессов найдено: {len(rows)}")
    print_table(headers, rows)
    log.info(f"Вывод списка процессов: {len(rows)} шт., сортировка={sort_by}")


# ─── Часть Б: Поиск и детали ─────────────────────────────────────────────────

def find_by_name(name: str):
    """Ищет процессы по подстроке в имени."""
    found = []
    for proc in psutil.process_iter(["pid", "name", "status", "cpu_percent", "memory_info", "username"]):
        try:
            if name.lower() in (proc.info["name"] or "").lower():
                ram_mb = proc.info["memory_info"].rss / 1024 / 1024 if proc.info["memory_info"] else 0
                found.append([
                    proc.info["pid"],
                    proc.info["name"],
                    proc.info["status"],
                    f"{proc.info['cpu_percent']:.1f}",
                    f"{ram_mb:.1f}",
                    proc.info["username"] or "",
                ])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    if not found:
        print(f"  Процессы с именем '{name}' не найдены.")
        log.info(f"Поиск '{name}': не найдено")
        return

    headers = ["PID", "Имя", "Статус", "CPU%", "RAM (MB)", "Пользователь"]
    print(f"\n  Найдено: {len(found)}")
    print_table(headers, found)
    log.info(f"Поиск '{name}': найдено {len(found)} процессов")


def process_details(pid: int):
    """Выводит детальную информацию о процессе."""
    try:
        proc = psutil.Process(pid)
        print(f"\n{'='*55}")
        print(f"  Детали процесса PID={pid}: {proc.name()}")
        print(f"{'='*55}")

        with proc.oneshot():
            print(f"  Статус:      {proc.status()}")
            print(f"  Exe:         {proc.exe()}")
            print(f"  Командная строка: {' '.join(proc.cmdline())}")
            print(f"  Пользователь: {proc.username()}")
            print(f"  CPU%:        {proc.cpu_percent(interval=0.5):.1f}")
            mem = proc.memory_info()
            print(f"  RAM RSS:     {format_bytes(mem.rss)}")
            print(f"  RAM VMS:     {format_bytes(mem.vms)}")

        # Открытые файлы
        try:
            files = proc.open_files()
            print(f"\n  Открытых файлов: {len(files)}")
            for f in files[:10]:
                print(f"    {f.path}")
            if len(files) > 10:
                print(f"    ... и ещё {len(files) - 10}")
        except psutil.AccessDenied:
            print("  Открытые файлы: нет доступа")

        # Сетевые соединения
        try:
            conns = proc.net_connections()
            print(f"\n  Сетевых соединений: {len(conns)}")
            for c in conns[:5]:
                laddr = f"{c.laddr.ip}:{c.laddr.port}" if c.laddr else "-"
                raddr = f"{c.raddr.ip}:{c.raddr.port}" if c.raddr else "-"
                print(f"    {c.type.name} {laddr} -> {raddr} [{c.status}]")
        except psutil.AccessDenied:
            print("  Соединения: нет доступа")

        # Дочерние процессы
        try:
            children = proc.children()
            print(f"\n  Дочерних процессов: {len(children)}")
            for ch in children:
                print(f"    PID={ch.pid} {ch.name()}")
        except psutil.AccessDenied:
            print("  Дочерние процессы: нет доступа")

        # Переменные окружения
        try:
            env = proc.environ()
            print(f"\n  Переменных окружения: {len(env)} (показаны первые 5)")
            for k, v in list(env.items())[:5]:
                print(f"    {k}={v[:60]}")
        except psutil.AccessDenied:
            print("  Переменные окружения: нет доступа")

        log.info(f"Просмотр деталей PID={pid}")

    except psutil.NoSuchProcess:
        print(f"  Процесс PID={pid} не существует.")
        log.warning(f"Детали PID={pid}: процесс не найден")
    except psutil.AccessDenied:
        print(f"  Нет прав доступа к PID={pid}.")
        log.error(f"Нет прав доступа к PID={pid}")


# ─── Часть В: Управление процессами ─────────────────────────────────────────

def _get_system_users():
    """Возвращает набор системных пользователей."""
    return {"root", "system", "daemon", "nobody", "www-data", "bin", "sys", "sync"}


def kill_process(pid: int, force: bool = False):
    """Завершает процесс. force=True — SIGKILL, False — SIGTERM."""
    if pid == SELF_PID:
        print("  ⛔ Нельзя завершить собственный процесс программы!")
        log.warning(f"Попытка завершить собственный процесс PID={pid} — заблокировано")
        return

    try:
        proc = psutil.Process(pid)
        pname = proc.name()
        puser = proc.username() or ""
    except psutil.NoSuchProcess:
        print(f"  Процесс PID={pid} не существует.")
        return
    except psutil.AccessDenied:
        print(f"  Нет прав доступа к PID={pid}.")
        return

    # Запрашиваем подтверждение для системных или низких PID
    need_confirm = pid < 100 or puser.lower() in _get_system_users()
    if need_confirm:
        warn = f"⚠ Процесс '{pname}' (PID={pid}, пользователь={puser}) может быть системным!"
        print(f"  {warn}")
        if not confirm(f"  Всё равно завершить PID={pid}?"):
            print("  Операция отменена.")
            log.info(f"Завершение PID={pid} ({pname}) — отменено пользователем")
            return

    try:
        if force:
            proc.kill()
            action = "SIGKILL"
        else:
            proc.terminate()
            action = "SIGTERM"
        print(f"  ✓ Сигнал {action} отправлен процессу '{pname}' (PID={pid})")
        log.info(f"Завершён процесс '{pname}' PID={pid}, сигнал={action}")
    except psutil.NoSuchProcess:
        print(f"  Процесс уже завершился.")
    except psutil.AccessDenied:
        print(f"  Нет прав для завершения PID={pid}.")
        log.error(f"Нет прав для завершения PID={pid}")


def suspend_process(pid: int):
    """Приостанавливает процесс."""
    try:
        proc = psutil.Process(pid)
        pname = proc.name()
        sys_name = platform.system()
        if sys_name == "Windows":
            proc.suspend()
        else:
            proc.send_signal(signal.SIGSTOP)
        print(f"  ✓ Процесс '{pname}' (PID={pid}) приостановлен.")
        log.info(f"Приостановлен процесс '{pname}' PID={pid}")
    except psutil.NoSuchProcess:
        print(f"  Процесс PID={pid} не существует.")
    except psutil.AccessDenied:
        print(f"  Нет прав для управления PID={pid}.")
        log.error(f"Нет прав для suspend PID={pid}")


def resume_process(pid: int):
    """Возобновляет приостановленный процесс."""
    try:
        proc = psutil.Process(pid)
        pname = proc.name()
        sys_name = platform.system()
        if sys_name == "Windows":
            proc.resume()
        else:
            proc.send_signal(signal.SIGCONT)
        print(f"  ✓ Процесс '{pname}' (PID={pid}) возобновлён.")
        log.info(f"Возобновлён процесс '{pname}' PID={pid}")
    except psutil.NoSuchProcess:
        print(f"  Процесс PID={pid} не существует.")
    except psutil.AccessDenied:
        print(f"  Нет прав для управления PID={pid}.")
        log.error(f"Нет прав для resume PID={pid}")


def set_priority(pid: int, level: int):
    """Устанавливает nice-значение процессу."""
    try:
        proc = psutil.Process(pid)
        pname = proc.name()
        proc.nice(level)
        print(f"  ✓ Приоритет процесса '{pname}' (PID={pid}) установлен: {level}")
        log.info(f"Приоритет PID={pid} ({pname}) установлен: {level}")
    except psutil.NoSuchProcess:
        print(f"  Процесс PID={pid} не существует.")
    except psutil.AccessDenied:
        print(f"  Нет прав для изменения приоритета PID={pid}.")
        log.error(f"Нет прав для set_priority PID={pid}")
    except ValueError as e:
        print(f"  Недопустимое значение приоритета: {e}")


# ─── Меню подсистемы ─────────────────────────────────────────────────────────

def run():
    while True:
        print("\n" + "█" * 55)
        print("   МЕНЕДЖЕР ПРОЦЕССОВ")
        print("█" * 55)
        print("  1. Список всех процессов")
        print("  2. Список с фильтрацией")
        print("  3. Найти процесс по имени")
        print("  4. Детали процесса (по PID)")
        print("  5. Завершить процесс (SIGTERM)")
        print("  6. Принудительно завершить (SIGKILL)")
        print("  7. Приостановить процесс")
        print("  8. Возобновить процесс")
        print("  9. Изменить приоритет процесса")
        print("  0. Назад в главное меню")
        print()

        choice = input("  Выбор: ").strip()

        if choice == "0":
            break
        elif choice == "1":
            sort_by = input("  Сортировать по [cpu/ram/pid/name]: ").strip() or "cpu"
            list_processes(sort_by=sort_by)
        elif choice == "2":
            user = input("  Пользователь (Enter — все): ").strip() or None
            min_cpu_str = input("  Мин. CPU% (Enter — без ограничения): ").strip()
            min_ram_str = input("  Мин. RAM MB (Enter — без ограничения): ").strip()
            min_cpu = float(min_cpu_str) if min_cpu_str else None
            min_ram = float(min_ram_str) if min_ram_str else None
            sort_by = input("  Сортировать по [cpu/ram/pid/name]: ").strip() or "cpu"
            list_processes(sort_by=sort_by, filter_user=user, min_cpu=min_cpu, min_ram=min_ram)
        elif choice == "3":
            name = input("  Введите имя (или часть): ").strip()
            if name:
                find_by_name(name)
        elif choice == "4":
            pid_str = input("  Введите PID: ").strip()
            if pid_str.isdigit():
                process_details(int(pid_str))
        elif choice in ("5", "6"):
            pid_str = input("  Введите PID: ").strip()
            if pid_str.isdigit():
                kill_process(int(pid_str), force=(choice == "6"))
        elif choice == "7":
            pid_str = input("  Введите PID: ").strip()
            if pid_str.isdigit():
                suspend_process(int(pid_str))
        elif choice == "8":
            pid_str = input("  Введите PID: ").strip()
            if pid_str.isdigit():
                resume_process(int(pid_str))
        elif choice == "9":
            pid_str = input("  Введите PID: ").strip()
            lvl_str = input("  Новый приоритет (nice, от -20 до 19): ").strip()
            if pid_str.isdigit() and lvl_str.lstrip("-").isdigit():
                set_priority(int(pid_str), int(lvl_str))
        else:
            print("  Неверный выбор.")

        input("\n  [Enter] — продолжить...")
