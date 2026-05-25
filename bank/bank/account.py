from datetime import datetime
from storage import load_users, save_users, append_transaction


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _parse_amount(raw: str) -> tuple[bool, float, str]:
    """Парсит строку как положительное число. Возвращает (ok, amount, error_msg)."""
    try:
        amount = float(raw.strip())
    except ValueError:
        return False, 0.0, "Сумма должна быть числом."
    if amount <= 0:
        return False, 0.0, "Сумма должна быть больше нуля."
    return True, amount, ""


def deposit(username: str) -> None:
    """Пополнение баланса."""
    print("\n--- Пополнение счёта ---")
    raw = input("Введите сумму: ").strip()
    ok, amount, msg = _parse_amount(raw)
    if not ok:
        print(f"Ошибка: {msg}")
        return

    users = load_users()
    users[username]["balance"] = round(users[username]["balance"] + amount, 2)
    save_users(users)

    append_transaction(username, {
        "type": "deposit",
        "amount": amount,
        "date": _now(),
        "note": "",
    })

    print(f"Счёт пополнен на {amount:.2f}. Текущий баланс: {users[username]['balance']:.2f} ₸")


def withdraw(username: str) -> None:
    """Снятие средств."""
    print("\n--- Снятие средств ---")
    raw = input("Введите сумму: ").strip()
    ok, amount, msg = _parse_amount(raw)
    if not ok:
        print(f"Ошибка: {msg}")
        return

    users = load_users()
    balance = users[username]["balance"]

    if amount > balance:
        print(f"Ошибка: недостаточно средств. Текущий баланс: {balance:.2f} ₸")
        return

    users[username]["balance"] = round(balance - amount, 2)
    save_users(users)

    append_transaction(username, {
        "type": "withdraw",
        "amount": amount,
        "date": _now(),
        "note": "",
    })

    print(f"Снято {amount:.2f}. Текущий баланс: {users[username]['balance']:.2f} ₸")


def transfer(username: str) -> None:
    """Перевод другому пользователю."""
    print("\n--- Перевод ---")
    recipient = input("Введите логин получателя: ").strip()

    if recipient == username:
        print("Ошибка: нельзя перевести средства самому себе.")
        return

    users = load_users()

    if recipient not in users:
        print(f"Ошибка: пользователь '{recipient}' не найден.")
        return

    raw = input("Введите сумму: ").strip()
    ok, amount, msg = _parse_amount(raw)
    if not ok:
        print(f"Ошибка: {msg}")
        return

    sender_balance = users[username]["balance"]
    if amount > sender_balance:
        print(f"Ошибка: недостаточно средств. Текущий баланс: {sender_balance:.2f} ₸")
        return

    # Атомарное списание и зачисление
    now = _now()
    users[username]["balance"] = round(sender_balance - amount, 2)
    users[recipient]["balance"] = round(users[recipient]["balance"] + amount, 2)
    save_users(users)

    append_transaction(username, {
        "type": "transfer_out",
        "amount": amount,
        "date": now,
        "note": f"→ {recipient}",
    })
    append_transaction(recipient, {
        "type": "transfer_in",
        "amount": amount,
        "date": now,
        "note": f"← {username}",
    })

    print(
        f"Переведено {amount:.2f} пользователю '{recipient}'. "
        f"Текущий баланс: {users[username]['balance']:.2f} ₸"
    )
