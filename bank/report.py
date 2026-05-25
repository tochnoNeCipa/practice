from storage import load_users, load_transactions

TYPE_LABELS = {
    "deposit": "Пополнение",
    "withdraw": "Снятие",
    "transfer_in": "Перевод вх.",
    "transfer_out": "Перевод исх.",
}

COL_DATE = 19
COL_TYPE = 14
COL_AMOUNT = 10
COL_NOTE = 15
TOTAL_WIDTH = COL_DATE + COL_TYPE + COL_AMOUNT + COL_NOTE + 3  # 3 пробела между колонками


def show_report(username: str):
    users = load_users()
    balance = users[username]["balance"]
    transactions = load_transactions(username)
    last_10 = transactions[-10:]

    sep = "=" * (TOTAL_WIDTH + 2)
    thin = "-" * (TOTAL_WIDTH + 2)

    print(f"\n{sep}")
    print(f"  Пользователь: {username}")
    print(f"  Баланс: {balance:.2f} ₸")
    print(sep)

    header = (
        "Дата".ljust(COL_DATE)
        + " " + "Тип".ljust(COL_TYPE)
        + " " + "Сумма".rjust(COL_AMOUNT)
        + " " + "Примечание".ljust(COL_NOTE)
    )
    print(header)
    print(thin)

    if not last_10:
        print("  (нет транзакций)")
    else:
        for tx in last_10:
            label = TYPE_LABELS.get(tx["type"], tx["type"])
            row = (
                tx["date"].ljust(COL_DATE)
                + " " + label.ljust(COL_TYPE)
                + " " + f"{tx['amount']:.2f}".rjust(COL_AMOUNT)
                + " " + tx["note"].ljust(COL_NOTE)
            )
            print(row)

    print(sep)
