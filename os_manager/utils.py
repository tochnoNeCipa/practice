# utils.py — Вспомогательные функции


def format_bytes(n):
    """Конвертирует байты в удобочитаемый формат."""
    if n < 1024:
        return f"{n} B"
    elif n < 1024 ** 2:
        return f"{n / 1024:.2f} KB"
    elif n < 1024 ** 3:
        return f"{n / 1024 ** 2:.2f} MB"
    else:
        return f"{n / 1024 ** 3:.2f} GB"


def format_uptime(seconds):
    """Конвертирует секунды в строку вида Xд Xч Xм Xс."""
    seconds = int(seconds)
    days = seconds // 86400
    seconds %= 86400
    hours = seconds // 3600
    seconds %= 3600
    minutes = seconds // 60
    secs = seconds % 60
    parts = []
    if days:
        parts.append(f"{days}д")
    if hours:
        parts.append(f"{hours}ч")
    if minutes:
        parts.append(f"{minutes}м")
    parts.append(f"{secs}с")
    return " ".join(parts)


def progress_bar(percent, width=20):
    """Возвращает текстовую прогресс-бару."""
    percent = max(0.0, min(100.0, float(percent)))
    filled = int(width * percent / 100)
    bar = "█" * filled + "░" * (width - filled)
    return f"[{bar}] {percent:.1f}%"


def print_table(headers, rows):
    """Выводит таблицу с выровненными столбцами."""
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))

    sep = "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"
    header_line = "|" + "|".join(f" {h:<{col_widths[i]}} " for i, h in enumerate(headers)) + "|"

    print(sep)
    print(header_line)
    print(sep)
    for row in rows:
        line = "|" + "|".join(f" {str(cell):<{col_widths[i]}} " for i, cell in enumerate(row)) + "|"
        print(line)
    print(sep)


def confirm(prompt):
    """Запрашивает подтверждение y/n, возвращает True/False."""
    while True:
        answer = input(f"{prompt} [y/n]: ").strip().lower()
        if answer == "y":
            return True
        elif answer == "n":
            return False
        else:
            print("Пожалуйста, введите 'y' или 'n'.")


if __name__ == "__main__":
    print("=== Тест format_bytes ===")
    for val in [0, 1023, 1024, 1_500_000, 2_000_000_000]:
        print(f"  {val:>15} -> {format_bytes(val)}")

    print("\n=== Тест format_uptime ===")
    for val in [0, 59, 3661, 90061, 172800]:
        print(f"  {val:>8}с -> {format_uptime(val)}")

    print("\n=== Тест progress_bar ===")
    for pct in [0, 25, 50, 75, 100]:
        print(f"  {pct:>3}% -> {progress_bar(pct)}")

    print("\n=== Тест print_table ===")
    headers = ["PID", "Имя", "CPU%", "RAM"]
    rows = [
        [1234, "python", "12.5", "45.2 MB"],
        [5678, "chrome", "3.1", "512.0 MB"],
        [91011, "bash", "0.0", "2.1 MB"],
    ]
    print_table(headers, rows)

    print("\n=== Тест confirm ===")
    result = confirm("Продолжить?")
    print(f"  Ответ: {result}")
