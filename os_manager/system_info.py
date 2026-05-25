# system_info.py — Информация о системе

import platform
import socket
import time
import urllib.request

import psutil

from logger import get_logger
from utils import format_bytes, format_uptime, progress_bar

log = get_logger("system_info")


def _section(title: str):
    width = 60
    print(f"\n{'='*width}")
    print(f"  {title}")
    print(f"{'='*width}")


def show_os_info():
    _section("Операционная система")
    uname = platform.uname()
    boot_time = psutil.boot_time()
    uptime_sec = time.time() - boot_time

    print(f"  ОС:              {uname.system} {uname.release}")
    print(f"  Версия:          {uname.version}")
    print(f"  Ядро:            {uname.release}")
    print(f"  Разрядность:     {platform.architecture()[0]}")
    print(f"  Hostname:        {socket.gethostname()}")
    try:
        import getpass
        user = getpass.getuser()
    except Exception:
        user = "неизвестно"
    print(f"  Пользователь:    {user}")
    boot_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(boot_time))
    print(f"  Последняя загрузка: {boot_str}")
    print(f"  Аптайм:          {format_uptime(uptime_sec)}")
    log.info("Выведена информация об ОС")


def show_cpu_info():
    _section("Процессор")
    cpu_freq = psutil.cpu_freq()
    print(f"  Модель:          {platform.processor() or 'недоступно'}")
    print(f"  Физических ядер: {psutil.cpu_count(logical=False)}")
    print(f"  Логических ядер: {psutil.cpu_count(logical=True)}")
    if cpu_freq:
        print(f"  Частота текущая: {cpu_freq.current:.0f} МГц")
        print(f"  Частота макс.:   {cpu_freq.max:.0f} МГц")

    print("\n  Замер загрузки CPU (1 сек)...")
    total_cpu = psutil.cpu_percent(interval=1)
    per_cpu = psutil.cpu_percent(percpu=True)
    print(f"\n  Общая загрузка:  {progress_bar(total_cpu)}")
    print("\n  По ядрам:")
    for i, pct in enumerate(per_cpu):
        print(f"    Ядро {i:<2}:       {progress_bar(pct, width=15)}")
    log.info(f"CPU загрузка: {total_cpu}%")


def show_memory_info():
    _section("Память")
    ram = psutil.virtual_memory()
    swap = psutil.swap_memory()

    print("  RAM:")
    print(f"    Всего:         {format_bytes(ram.total)}")
    print(f"    Использовано:  {format_bytes(ram.used)}")
    print(f"    Свободно:      {format_bytes(ram.available)}")
    print(f"    Загрузка:      {progress_bar(ram.percent)}")

    print("\n  Swap:")
    print(f"    Всего:         {format_bytes(swap.total)}")
    print(f"    Использовано:  {format_bytes(swap.used)}")
    print(f"    Свободно:      {format_bytes(swap.free)}")
    print(f"    Загрузка:      {progress_bar(swap.percent)}")
    log.info(f"RAM использовано: {format_bytes(ram.used)} / {format_bytes(ram.total)}")


def show_network_info():
    _section("Сеть")
    interfaces = psutil.net_if_addrs()
    import socket as _socket

    AF_INET = _socket.AF_INET
    AF_INET6 = _socket.AF_INET6
    try:
        AF_LINK = psutil.AF_LINK
    except AttributeError:
        AF_LINK = getattr(_socket, "AF_PACKET", -1)

    for iface, addrs in interfaces.items():
        print(f"\n  Интерфейс: {iface}")
        for addr in addrs:
            if addr.family == AF_INET:
                print(f"    IPv4:  {addr.address}")
            elif addr.family == AF_INET6:
                print(f"    IPv6:  {addr.address}")
            elif addr.family == AF_LINK:
                print(f"    MAC:   {addr.address}")

    print("\n  Внешний IP:")
    try:
        with urllib.request.urlopen("https://api.ipify.org", timeout=5) as resp:
            external_ip = resp.read().decode("utf-8").strip()
        print(f"    {external_ip}")
        log.info(f"Внешний IP: {external_ip}")
    except Exception as e:
        print("    Не удалось получить (нет интернета или ошибка)")
        log.warning(f"Не удалось получить внешний IP: {e}")


def run():
    print("\n" + "█" * 60)
    print("   ИНФОРМАЦИЯ О СИСТЕМЕ")
    print("█" * 60)
    show_os_info()
    show_cpu_info()
    show_memory_info()
    show_network_info()
    print()
    input("  [Enter] — вернуться в меню...")
