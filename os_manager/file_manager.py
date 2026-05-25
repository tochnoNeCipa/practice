# file_manager.py — Файловый менеджер

import hashlib
import os
import shutil
import stat
import time
import zipfile
from datetime import datetime
from pathlib import Path

from logger import get_logger
from utils import confirm, format_bytes, print_table

log = get_logger("file_manager")

current_dir = Path.cwd()


# ─── Часть А: Навигация и просмотр ───────────────────────────────────────────

def list_dir():
    """Выводит содержимое current_dir таблицей."""
    global current_dir
    print(f"\n  Директория: {current_dir}\n")
    headers = ["Имя", "Тип", "Размер", "Изменён", "Права"]
    rows = []
    try:
        entries = sorted(current_dir.iterdir(), key=lambda e: (e.is_file(), e.name.lower()))
        for entry in entries:
            try:
                st = entry.stat()
                ftype = "Файл" if entry.is_file() else "Папка"
                size = format_bytes(st.st_size) if entry.is_file() else "-"
                mtime = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")
                mode = stat.filemode(st.st_mode)
                rows.append([entry.name, ftype, size, mtime, mode])
            except (PermissionError, OSError):
                rows.append([entry.name, "?", "-", "-", "-"])
        if not rows:
            print("  (директория пуста)")
        else:
            print_table(headers, rows)
        log.info(f"Просмотр директории: {current_dir}, объектов: {len(rows)}")
    except PermissionError:
        print(f"  Нет прав доступа к {current_dir}")
        log.error(f"Нет прав доступа к {current_dir}")


def change_dir(path: str):
    """Переходит в указанную директорию. Поддерживает .., абсолютные и относительные пути."""
    global current_dir
    target = (current_dir / path).resolve()
    if not target.exists():
        print(f"  Директория не найдена: {target}")
        return
    if not target.is_dir():
        print(f"  Это не директория: {target}")
        return
    current_dir = target
    print(f"  Текущая директория: {current_dir}")
    log.info(f"Переход в директорию: {current_dir}")


def show_tree(depth: int = 2):
    """Рекурсивно выводит дерево директорий до указанной глубины."""
    print(f"\n  {current_dir}")
    _print_tree(current_dir, prefix="  ", depth=depth, current=0)
    log.info(f"Дерево директорий: {current_dir}, глубина={depth}")


def _print_tree(directory: Path, prefix: str, depth: int, current: int):
    if current >= depth:
        return
    try:
        entries = sorted(directory.iterdir(), key=lambda e: (e.is_file(), e.name))
    except PermissionError:
        print(f"{prefix}[нет доступа]")
        return
    for i, entry in enumerate(entries):
        connector = "└── " if i == len(entries) - 1 else "├── "
        label = entry.name + ("/" if entry.is_dir() else "")
        print(f"{prefix}{connector}{label}")
        if entry.is_dir():
            extension = "    " if i == len(entries) - 1 else "│   "
            _print_tree(entry, prefix + extension, depth, current + 1)


# ─── Часть Б: Операции с файлами ─────────────────────────────────────────────

def create_file(name: str):
    """Создаёт новый файл в текущей директории."""
    target = current_dir / name
    if target.exists():
        print(f"  Файл уже существует: {target}")
        return
    target.touch()
    print(f"  ✓ Файл создан: {target}")
    log.info(f"Создан файл: {target}")


def create_folder(name: str):
    """Создаёт новую папку (включая промежуточные директории)."""
    target = current_dir / name
    os.makedirs(target, exist_ok=True)
    print(f"  ✓ Папка создана: {target}")
    log.info(f"Создана папка: {target}")


def copy_item(src: str, dst: str):
    """Копирует файл или директорию с подтверждением при перезаписи."""
    src_path = (current_dir / src).resolve()
    dst_path = (current_dir / dst).resolve()
    if not src_path.exists():
        print(f"  Источник не найден: {src_path}")
        return
    if dst_path.exists():
        if not confirm(f"  '{dst_path.name}' уже существует. Перезаписать?"):
            print("  Отменено.")
            return
    try:
        if src_path.is_dir():
            shutil.copytree(src_path, dst_path, dirs_exist_ok=True)
        else:
            shutil.copy2(src_path, dst_path)
        print(f"  ✓ Скопировано: {src_path.name} → {dst_path}")
        log.info(f"Копирование: {src_path} → {dst_path}")
    except Exception as e:
        print(f"  Ошибка копирования: {e}")
        log.error(f"Ошибка копирования {src_path} → {dst_path}: {e}")


def move_item(src: str, dst: str):
    """Перемещает или переименовывает файл/директорию."""
    src_path = (current_dir / src).resolve()
    dst_path = (current_dir / dst).resolve()
    if not src_path.exists():
        print(f"  Источник не найден: {src_path}")
        return
    try:
        shutil.move(str(src_path), str(dst_path))
        print(f"  ✓ Перемещено: {src_path.name} → {dst_path}")
        log.info(f"Перемещение: {src_path} → {dst_path}")
    except Exception as e:
        print(f"  Ошибка: {e}")
        log.error(f"Ошибка перемещения {src_path}: {e}")


def delete_item(name: str):
    """Удаляет файл (без подтверждения) или директорию (с подтверждением если не пуста)."""
    target = (current_dir / name).resolve()
    if not target.exists():
        print(f"  Не найдено: {target}")
        return
    try:
        if target.is_file():
            target.unlink()
            print(f"  ✓ Файл удалён: {target.name}")
            log.info(f"Удалён файл: {target}")
        else:
            is_empty = not any(target.iterdir())
            if not is_empty:
                if not confirm(f"  Папка '{name}' не пуста. Удалить со всем содержимым?"):
                    print("  Отменено.")
                    return
            shutil.rmtree(target)
            print(f"  ✓ Папка удалена: {target.name}")
            log.info(f"Удалена папка: {target}")
    except Exception as e:
        print(f"  Ошибка удаления: {e}")
        log.error(f"Ошибка удаления {target}: {e}")


# ─── Часть В: Поиск и анализ ─────────────────────────────────────────────────

def search(pattern: str, search_dir: str = None):
    """Рекурсивный поиск файлов по шаблону (*.py, report_??.txt)."""
    base = Path(search_dir).resolve() if search_dir else current_dir
    print(f"\n  Поиск '{pattern}' в {base}...")
    results = list(base.rglob(pattern))
    if not results:
        print("  Ничего не найдено.")
    else:
        headers = ["Путь", "Размер", "Изменён"]
        rows = []
        for p in results:
            try:
                st = p.stat()
                rows.append([str(p), format_bytes(st.st_size),
                              datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")])
            except OSError:
                rows.append([str(p), "-", "-"])
        print(f"  Найдено: {len(rows)}")
        print_table(headers, rows)
    log.info(f"Поиск '{pattern}' в {base}: найдено {len(results)}")


def find_large_files(directory: str = None, min_mb: float = 10):
    """Находит файлы крупнее указанного размера."""
    base = Path(directory).resolve() if directory else current_dir
    min_bytes = min_mb * 1024 * 1024
    print(f"\n  Файлы крупнее {min_mb} МБ в {base}...")
    results = []
    for p in base.rglob("*"):
        if p.is_file():
            try:
                sz = p.stat().st_size
                if sz >= min_bytes:
                    results.append((p, sz))
            except OSError:
                pass
    results.sort(key=lambda x: x[1], reverse=True)
    if not results:
        print("  Таких файлов нет.")
    else:
        print_table(["Файл", "Размер"], [[str(p), format_bytes(sz)] for p, sz in results])
    log.info(f"Поиск крупных файлов (>{min_mb}МБ) в {base}: найдено {len(results)}")


def find_recent_files(directory: str = None, days: int = 7):
    """Находит файлы, изменённые за последние N дней."""
    base = Path(directory).resolve() if directory else current_dir
    cutoff = time.time() - days * 86400
    print(f"\n  Файлы за последние {days} дней в {base}...")
    results = []
    for p in base.rglob("*"):
        if p.is_file():
            try:
                mtime = p.stat().st_mtime
                if mtime >= cutoff:
                    results.append((p, mtime))
            except OSError:
                pass
    results.sort(key=lambda x: x[1], reverse=True)
    if not results:
        print("  Таких файлов нет.")
    else:
        print_table(["Файл", "Изменён"],
                    [[str(p), datetime.fromtimestamp(mt).strftime("%Y-%m-%d %H:%M")]
                     for p, mt in results])
    log.info(f"Поиск файлов за {days} дней в {base}: найдено {len(results)}")


def dir_stats(directory: str = None):
    """Подсчитывает суммарный размер, кол-во файлов/папок, топ-10, разбивку по расширениям."""
    base = Path(directory).resolve() if directory else current_dir
    print(f"\n  Статистика: {base}")
    total_size = 0
    file_count = 0
    dir_count = 0
    ext_stats = {}
    all_files = []
    for p in base.rglob("*"):
        try:
            if p.is_file():
                sz = p.stat().st_size
                total_size += sz
                file_count += 1
                ext = p.suffix.lower() or "(без расширения)"
                ext_stats[ext] = ext_stats.get(ext, 0) + sz
                all_files.append((p, sz))
            elif p.is_dir():
                dir_count += 1
        except OSError:
            pass

    print(f"\n  Итого: файлов={file_count}, папок={dir_count}, размер={format_bytes(total_size)}")

    if all_files:
        print(f"\n  Топ-10 самых больших файлов:")
        top10 = sorted(all_files, key=lambda x: x[1], reverse=True)[:10]
        print_table(["Файл", "Размер"], [[str(p), format_bytes(sz)] for p, sz in top10])

    if ext_stats:
        print(f"\n  Разбивка по расширениям:")
        ext_sorted = sorted(ext_stats.items(), key=lambda x: x[1], reverse=True)
        print_table(["Расширение", "Размер"], [[ext, format_bytes(sz)] for ext, sz in ext_sorted])

    log.info(f"Статистика {base}: {file_count} файлов, {format_bytes(total_size)}")


def file_hash(filepath: str):
    """Вычисляет MD5 и SHA256 хэш файла через hashlib."""
    target = (current_dir / filepath).resolve()
    if not target.is_file():
        print(f"  Файл не найден: {target}")
        return
    md5 = hashlib.md5()
    sha256 = hashlib.sha256()
    try:
        with open(target, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                md5.update(chunk)
                sha256.update(chunk)
        print(f"\n  Файл:   {target}")
        print(f"  MD5:    {md5.hexdigest()}")
        print(f"  SHA256: {sha256.hexdigest()}")
        log.info(f"Хэш файла {target.name}: MD5={md5.hexdigest()[:8]}...")
    except Exception as e:
        print(f"  Ошибка чтения: {e}")
        log.error(f"Ошибка хэширования {target}: {e}")


# ─── ZIP-архивы ──────────────────────────────────────────────────────────────

def create_zip(source: str, destination: str):
    """Запаковывает файл или директорию в ZIP-архив."""
    src = (current_dir / source).resolve()
    dst = (current_dir / destination).resolve()
    if not src.exists():
        print(f"  Источник не найден: {src}")
        return
    try:
        with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zf:
            if src.is_file():
                zf.write(src, src.name)
            else:
                for file in src.rglob("*"):
                    zf.write(file, file.relative_to(src.parent))
        print(f"  ✓ Архив создан: {dst.name} ({format_bytes(dst.stat().st_size)})")
        log.info(f"Создан ZIP: {dst}")
    except Exception as e:
        print(f"  Ошибка создания архива: {e}")
        log.error(f"Ошибка создания ZIP {dst}: {e}")


def extract_zip(archive: str, destination: str):
    """Распаковывает ZIP-архив."""
    arc = (current_dir / archive).resolve()
    dst = (current_dir / destination).resolve()
    if not arc.is_file():
        print(f"  Архив не найден: {arc}")
        return
    try:
        os.makedirs(dst, exist_ok=True)
        with zipfile.ZipFile(arc, "r") as zf:
            zf.extractall(dst)
        print(f"  ✓ Распаковано в: {dst}")
        log.info(f"Распакован ZIP: {arc.name} → {dst}")
    except Exception as e:
        print(f"  Ошибка распаковки: {e}")
        log.error(f"Ошибка распаковки {arc}: {e}")


def list_zip(archive: str):
    """Показывает содержимое ZIP-архива без распаковки."""
    arc = (current_dir / archive).resolve()
    if not arc.is_file():
        print(f"  Архив не найден: {arc}")
        return
    try:
        with zipfile.ZipFile(arc, "r") as zf:
            info_list = zf.infolist()
        print(f"\n  Содержимое: {arc.name}")
        print_table(["Имя", "Размер", "Сжато"],
                    [[i.filename, format_bytes(i.file_size), format_bytes(i.compress_size)]
                     for i in info_list])
        log.info(f"Просмотр ZIP {arc.name}: {len(info_list)} файлов")
    except Exception as e:
        print(f"  Ошибка чтения архива: {e}")
        log.error(f"Ошибка чтения ZIP {arc}: {e}")


# ─── Меню подсистемы ─────────────────────────────────────────────────────────

def run():
    """Точка входа — меню файлового менеджера."""
    while True:
        print(f"\n{'█'*55}")
        print(f"   ФАЙЛОВЫЙ МЕНЕДЖЕР")
        print(f"   {current_dir}")
        print(f"{'█'*55}")
        print("  1.  Просмотр директории")
        print("  2.  Сменить директорию")
        print("  3.  Дерево директорий")
        print("  4.  Создать файл")
        print("  5.  Создать папку")
        print("  6.  Копировать")
        print("  7.  Переместить / переименовать")
        print("  8.  Удалить")
        print("  9.  Поиск по шаблону")
        print("  10. Найти большие файлы")
        print("  11. Найти недавние файлы")
        print("  12. Статистика директории")
        print("  13. Хэш файла")
        print("  14. Создать ZIP")
        print("  15. Распаковать ZIP")
        print("  16. Содержимое ZIP")
        print("  0.  Назад")
        print()
        choice = input("  Выбор: ").strip()

        if choice == "0":
            break
        elif choice == "1":
            list_dir()
        elif choice == "2":
            path = input("  Путь (или '..'): ").strip()
            if path:
                change_dir(path)
        elif choice == "3":
            d = input("  Глубина [2]: ").strip()
            show_tree(int(d) if d.isdigit() else 2)
        elif choice == "4":
            name = input("  Имя файла: ").strip()
            if name:
                create_file(name)
        elif choice == "5":
            name = input("  Имя папки: ").strip()
            if name:
                create_folder(name)
        elif choice == "6":
            src = input("  Источник: ").strip()
            dst = input("  Назначение: ").strip()
            if src and dst:
                copy_item(src, dst)
        elif choice == "7":
            src = input("  Источник: ").strip()
            dst = input("  Назначение: ").strip()
            if src and dst:
                move_item(src, dst)
        elif choice == "8":
            name = input("  Имя файла/папки: ").strip()
            if name:
                delete_item(name)
        elif choice == "9":
            pattern = input("  Шаблон (*.py, *.txt...): ").strip()
            if pattern:
                search(pattern)
        elif choice == "10":
            mb = input("  Мин. размер (МБ) [10]: ").strip()
            find_large_files(min_mb=float(mb) if mb else 10)
        elif choice == "11":
            days = input("  За последние N дней [7]: ").strip()
            find_recent_files(days=int(days) if days.isdigit() else 7)
        elif choice == "12":
            dir_stats()
        elif choice == "13":
            name = input("  Имя файла: ").strip()
            if name:
                file_hash(name)
        elif choice == "14":
            src = input("  Источник: ").strip()
            dst = input("  Имя архива (.zip): ").strip()
            if src and dst:
                create_zip(src, dst)
        elif choice == "15":
            arc = input("  Архив (.zip): ").strip()
            dst = input("  Куда распаковать: ").strip()
            if arc and dst:
                extract_zip(arc, dst)
        elif choice == "16":
            arc = input("  Архив (.zip): ").strip()
            if arc:
                list_zip(arc)
        else:
            print("  Неверный выбор.")

        if choice != "0":
            input("\n  [Enter] — продолжить...")
