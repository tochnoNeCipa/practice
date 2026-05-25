import hashlib
import re
from storage import load_users, save_users

MAX_FAILED_ATTEMPTS = 3


def hash_password(password: str) :
    return hashlib.sha256(password.encode()).hexdigest()


def check_password(input_password: str, stored_hash: str) :
    return hash_password(input_password) == stored_hash


def validate_username(username: str) -> tuple[bool, str]:
    """Проверяет логин: только латинские буквы и цифры, минимум 3 символа."""
    if len(username) < 3:
        return False, "Логин должен содержать не менее 3 символов."
    if not re.fullmatch(r"[a-zA-Z0-9]+", username):
        return False, "Логин может содержать только латинские буквы и цифры."
    return True, ""


def validate_password(password: str) -> tuple[bool, str]:
    """Проверяет пароль: минимум 6 символов."""
    if len(password) < 6:
        return False, "Пароль должен содержать не менее 6 символов."
    return True, ""


def register():
    """Регистрирует нового пользователя. Возвращает True при успехе."""
    print("\n--- Регистрация ---")
    username = input("Введите логин: ").strip()

    ok, msg = validate_username(username)
    if not ok:
        print(f"Ошибка: {msg}")
        return False

    users = load_users()
    if username in users:
        print("Ошибка: пользователь с таким логином уже существует.")
        return False

    password = input("Введите пароль: ").strip()
    ok, msg = validate_password(password)
    if not ok:
        print(f"Ошибка: {msg}")
        return False

    users[username] = {
        "password_hash": hash_password(password),
        "balance": 0.0,
        "blocked": False,
        "failed_attempts": 0,
    }
    save_users(users)
    print(f"Пользователь '{username}' успешно зарегистрирован!")
    return True


def login():
    """
    Выполняет вход пользователя.
    Возвращает имя пользователя при успехе, None при неудаче.
    """
    print("\n--- Вход ---")
    username = input("Логин: ").strip()
    users = load_users()

    if username not in users:
        print("Ошибка: пользователь не найден.")
        return None

    user = users[username]

    if user["blocked"]:
        print("Ошибка: аккаунт заблокирован из-за слишком многих неудачных попыток входа.")
        return None

    password = input("Пароль: ").strip()

    if check_password(password, user["password_hash"]):
        user["failed_attempts"] = 0
        save_users(users)
        print(f"Добро пожаловать, {username}!")
        return username
    else:
        user["failed_attempts"] += 1
        remaining = MAX_FAILED_ATTEMPTS - user["failed_attempts"]

        if user["failed_attempts"] >= MAX_FAILED_ATTEMPTS:
            user["blocked"] = True
            save_users(users)
            print("Неверный пароль. Аккаунт заблокирован после превышения числа попыток.")
        else:
            save_users(users)
            print(f"Неверный пароль. Осталось попыток: {remaining}.")

        return None
