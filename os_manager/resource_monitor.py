# resource_monitor.py — Мониторинг ресурсов

import csv
import os
import platform
import threading
import time
from datetime import datetime

import psutil

from logger import get_logger
from utils import format_bytes, print_table, progress_bar

log = get_logger("resource_monitor")

# Глобальный stop_event для мониторинга (используется при завершении из main)
_monitor_stop_event = None


def _clear():
    os.system("cls" if os.name == "nt" else "clear")


def _collect_metrics():
    """Собирает текущие метрики системы."""
    cpu_total = psutil.cpu_percent(interval=None)
    cpu_per = psutil.cpu_percent(percpu=True, interval=None)
    ram = psutil.virtual_memory()
    swap = psutil.swap_memory()
    disks = []
    for part in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(part.mountpoint)
            disks.append((part.mountpoint, usage))
        except (PermissionError, OSError):
            pass
    net = psutil.net_io_counters()
    proc_count = len(psutil.pids())
    return {
        "cpu_total": cpu_total,
        "cpu_per": cpu_per,
        "ram": ram,
        "swap": swap,
        "disks": disks,
        "net": net,
        "proc_count": proc_count,
        "ts": datetime.now().strftime("%H:%M:%S"),
    }


def _print_summary(m, prev_net=None):
    print(f"\n  ╔══════════════════════════════════════════════════════╗")
    print(f"  ║  OS MANAGER — Мониторинг ресурсов       {m['ts']}  ║")
    print(f"  ╚══════════════════════════════════════════════════════╝")

    print(f"\n  CPU  {progress_bar(m['cpu_total'], 30)}")
    for i, pct in enumerate(m['cpu_per']):
        print(f"    Ядро {i:<2} {progress_bar(pct, 20)}")

    r = m['ram']
    print(f"\n  RAM  {progress_bar(r.percent, 30)}  {format_bytes(r.used)}/{format_bytes(r.total)}")
    s = m['swap']
    if s.total > 0:
        print(f"  SWP  {progress_bar(s.percent, 30)}  {format_bytes(s.used)}/{format_bytes(s.total)}")

    print(f"\n  Диски:")
    for mount, usage in m['disks']:
        print(f"    {mount:<15} {progress_bar(usage.percent, 20)}  {format_bytes(usage.used)}/{format_bytes(usage.total)}")

    if prev_net:
        sent_kb = (m['net'].bytes_sent - prev_net.bytes_sent) / 1024
        recv_kb = (m['net'].bytes_recv - prev_net.bytes_recv) / 1024
        print(f"\n  Сеть:  ↑ {sent_kb:.1f} КБ/с  ↓ {recv_kb:.1f} КБ/с")

    print(f"\n  Процессов: {m['proc_count']}")

    # Топ-5 по CPU
    procs = []
    for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_info"]):
        try:
            procs.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    top_cpu = sorted(procs, key=lambda p: p["cpu_percent"] or 0, reverse=True)[:5]
    top_ram = sorted(procs, key=lambda p: (p["memory_info"].rss if p["memory_info"] else 0), reverse=True)[:5]

    print(f"\n  Топ-5 по CPU:")
    print_table(["PID", "Имя", "CPU%"],
                [[p["pid"], (p["name"] or "")[:25], f"{p['cpu_percent']:.1f}"] for p in top_cpu])

    print(f"\n  Топ-5 по RAM:")
    print_table(["PID", "Имя", "RAM"],
                [[p["pid"], (p["name"] or "")[:25],
                  format_bytes(p["memory_info"].rss if p["memory_info"] else 0)]
                 for p in top_ram])

    print(f"\n  [Введите q + Enter для остановки]")


# ─── Часть А: Живой мониторинг ───────────────────────────────────────────────

def start_monitor(interval: int = 2):
    """Запускает живой мониторинг ресурсов в фоновом потоке."""
    global _monitor_stop_event
    stop_event = threading.Event()
    _monitor_stop_event = stop_event
    prev_net = [None]

    # Инициализируем cpu_percent
    psutil.cpu_percent(interval=None)
    psutil.cpu_percent(percpu=True, interval=None)

    def monitor_loop():
        while not stop_event.is_set():
            m = _collect_metrics()
            _clear()
            _print_summary(m, prev_net[0])
            prev_net[0] = m["net"]
            stop_event.wait(interval)

    thread = threading.Thread(target=monitor_loop, daemon=True)
    thread.start()
    log.info("Мониторинг ресурсов запущен")

    try:
        while True:
            cmd = input().strip().lower()
            if cmd == "q":
                break
    except (EOFError, KeyboardInterrupt):
        pass

    stop_event.set()
    thread.join(timeout=interval + 1)
    _clear()
    print("  Мониторинг остановлен.")
    log.info("Мониторинг ресурсов остановлен")


# ─── Часть Б: Запись метрик в CSV ────────────────────────────────────────────

def record_metrics(filename: str = "metrics.csv", interval: int = 2):
    """Записывает метрики в CSV и выводит статистику после остановки."""
    stop_event = threading.Event()
    filepath = os.path.join(os.path.dirname(__file__), filename)

    psutil.cpu_percent(interval=None)
    prev_net = [psutil.net_io_counters()]

    def record_loop():
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["datetime", "cpu", "ram", "swap", "net_sent_kb", "net_recv_kb"])
            while not stop_event.is_set():
                m = _collect_metrics()
                net = m["net"]
                sent_kb = (net.bytes_sent - prev_net[0].bytes_sent) / 1024
                recv_kb = (net.bytes_recv - prev_net[0].bytes_recv) / 1024
                prev_net[0] = net
                writer.writerow([
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    f"{m['cpu_total']:.1f}",
                    f"{m['ram'].percent:.1f}",
                    f"{m['swap'].percent:.1f}",
                    f"{sent_kb:.1f}",
                    f"{recv_kb:.1f}",
                ])
                f.flush()
                stop_event.wait(interval)

    thread = threading.Thread(target=record_loop, daemon=True)
    thread.start()
    print(f"  Запись метрик в {filepath}")
    print("  Нажмите Enter для остановки...")
    log.info(f"Запись метрик в CSV: {filepath}")

    try:
        input()
    except (EOFError, KeyboardInterrupt):
        pass

    stop_event.set()
    thread.join(timeout=interval + 1)
    print(f"  Запись завершена. Анализ данных...")

    # Читаем и считаем статистику
    try:
        cols = {"cpu": [], "ram": [], "swap": [], "net_sent_kb": [], "net_recv_kb": []}
        with open(filepath, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                for key in cols:
                    try:
                        cols[key].append(float(row[key]))
                    except (ValueError, KeyError):
                        pass

        print(f"\n  Статистика ({sum(len(v) for v in cols.values()) // len(cols)} измерений):")
        headers = ["Метрика", "Среднее", "Мин", "Макс"]
        rows = []
        labels = {"cpu": "CPU%", "ram": "RAM%", "swap": "Swap%",
                  "net_sent_kb": "Отправлено КБ/с", "net_recv_kb": "Получено КБ/с"}
        for key, values in cols.items():
            if values:
                rows.append([labels[key], f"{sum(values)/len(values):.1f}",
                             f"{min(values):.1f}", f"{max(values):.1f}"])
        print_table(headers, rows)
        log.info(f"CSV статистика записана: {filepath}")
    except Exception as e:
        print(f"  Ошибка анализа: {e}")
        log.error(f"Ошибка анализа CSV {filepath}: {e}")


# ─── Часть В: Пороговые уведомления ─────────────────────────────────────────

def set_alert(cpu_threshold: float = None, ram_threshold: float = None):
    """Запускает фоновый поток проверки порогов CPU и RAM."""
    if cpu_threshold is None and ram_threshold is None:
        print("  Укажите хотя бы один порог.")
        return

    stop_event = threading.Event()
    last_alert = {"cpu": 0, "ram": 0}
    COOLDOWN = 60

    def alert_loop():
        while not stop_event.is_set():
            now = time.time()
            cpu = psutil.cpu_percent(interval=1)
            ram = psutil.virtual_memory().percent

            if cpu_threshold is not None and cpu > cpu_threshold:
                if now - last_alert["cpu"] >= COOLDOWN:
                    msg = f"⚠ CPU превышен порог: {cpu:.1f}% > {cpu_threshold}%"
                    print(f"\n  {msg}")
                    log.warning(msg)
                    last_alert["cpu"] = now

            if ram_threshold is not None and ram > ram_threshold:
                if now - last_alert["ram"] >= COOLDOWN:
                    msg = f"⚠ RAM превышен порог: {ram:.1f}% > {ram_threshold}%"
                    print(f"\n  {msg}")
                    log.warning(msg)
                    last_alert["ram"] = now

            stop_event.wait(5)

    thread = threading.Thread(target=alert_loop, daemon=True)
    thread.start()

    thresholds = []
    if cpu_threshold:
        thresholds.append(f"CPU>{cpu_threshold}%")
    if ram_threshold:
        thresholds.append(f"RAM>{ram_threshold}%")
    print(f"  Мониторинг порогов активен: {', '.join(thresholds)}")
    print("  Нажмите Enter для остановки...")
    log.info(f"Пороговые уведомления запущены: {', '.join(thresholds)}")

    try:
        input()
    except (EOFError, KeyboardInterrupt):
        pass

    stop_event.set()
    thread.join(timeout=6)
    print("  Мониторинг порогов остановлен.")
    log.info("Пороговые уведомления остановлены")


# ─── Меню подсистемы ─────────────────────────────────────────────────────────

def run():
    """Точка входа — меню мониторинга ресурсов."""
    while True:
        print("\n" + "█" * 55)
        print("   МОНИТОРИНГ РЕСУРСОВ")
        print("█" * 55)
        print("  1. Живой мониторинг")
        print("  2. Запись метрик в CSV")
        print("  3. Пороговые уведомления")
        print("  0. Назад")
        print()
        choice = input("  Выбор: ").strip()

        if choice == "0":
            break
        elif choice == "1":
            iv = input("  Интервал обновления (сек) [2]: ").strip()
            start_monitor(interval=int(iv) if iv.isdigit() else 2)
        elif choice == "2":
            fname = input("  Имя файла [metrics.csv]: ").strip() or "metrics.csv"
            iv = input("  Интервал записи (сек) [2]: ").strip()
            record_metrics(filename=fname, interval=int(iv) if iv.isdigit() else 2)
        elif choice == "3":
            cpu_str = input("  Порог CPU% (Enter — без ограничения): ").strip()
            ram_str = input("  Порог RAM% (Enter — без ограничения): ").strip()
            cpu_t = float(cpu_str) if cpu_str else None
            ram_t = float(ram_str) if ram_str else None
            set_alert(cpu_threshold=cpu_t, ram_threshold=ram_t)
        else:
            print("  Неверный выбор.")

        if choice != "0":
            input("\n  [Enter] — продолжить...")
