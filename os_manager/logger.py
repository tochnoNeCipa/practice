# logger.py — Система логирования

import logging
import os
from logging.handlers import RotatingFileHandler

LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")
LOG_FILE = os.path.join(LOG_DIR, "os_manager.log")
LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

os.makedirs(LOG_DIR, exist_ok=True)

_loggers = {}


def get_logger(module_name: str) -> logging.Logger:
    """Возвращает готовый логгер для указанного модуля."""
    if module_name in _loggers:
        return _loggers[module_name]

    logger = logging.getLogger(module_name)
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        handler = RotatingFileHandler(
            LOG_FILE,
            maxBytes=1 * 1024 * 1024,  # 1 МБ
            backupCount=3,
            encoding="utf-8",
        )
        handler.setFormatter(logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT))
        logger.addHandler(handler)

    _loggers[module_name] = logger
    return logger


LEVEL_ORDER = {
    "DEBUG": 10,
    "INFO": 20,
    "WARNING": 30,
    "ERROR": 40,
    "CRITICAL": 50,
}


def show_logs(n: int = 50, level: str = None):
    """Читает файл лога и выводит последние n строк (с фильтрацией по уровню)."""
    if not os.path.exists(LOG_FILE):
        print("Файл логов не найден.")
        return

    min_level = LEVEL_ORDER.get(level.upper(), 0) if level else 0

    with open(LOG_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    if min_level:
        filtered = []
        for line in lines:
            parts = line.split(" | ")
            if len(parts) >= 2:
                line_level = parts[1].strip()
                if LEVEL_ORDER.get(line_level, 0) >= min_level:
                    filtered.append(line)
        lines = filtered

    output = lines[-n:]
    if not output:
        print("Нет записей, соответствующих фильтру.")
    else:
        print(f"\n{'='*60}")
        print(f"  Последние {len(output)} записей лога" + (f" (уровень >= {level.upper()})" if level else ""))
        print(f"{'='*60}")
        for line in output:
            print(line, end="")
        print()


def run():
    """Показывает последние логи (точка входа из главного меню)."""
    try:
        n_str = input("Сколько последних строк показать? [50]: ").strip()
        n = int(n_str) if n_str else 50
        lvl = input("Фильтр по уровню (DEBUG/INFO/WARNING/ERROR, Enter — все): ").strip()
        show_logs(n=n, level=lvl if lvl else None)
    except ValueError:
        print("Некорректный ввод.")


if __name__ == "__main__":
    log = get_logger("test")
    log.debug("Тестовое DEBUG сообщение")
    log.info("Тестовое INFO сообщение")
    log.warning("Тестовое WARNING сообщение")
    log.error("Тестовое ERROR сообщение")
    log.critical("Тестовое CRITICAL сообщение")
    print(f"Логи записаны в: {LOG_FILE}")
    show_logs(n=10)
    show_logs(n=10, level="WARNING")
