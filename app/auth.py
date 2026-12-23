from db import DB, DBError


class AuthError(Exception):
    """Неверный вход или пустые поля."""


class Authenticator:
    def __init__(self, db: DB):
        self.db = db

    def login(self, login: str, password: str) -> str:
        login = (login or "").strip()
        if not login or not password:
            raise AuthError("Введите логин и пароль.")

        try:
            with self.db.connect() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT full_name
                        FROM app_user
                        WHERE login = %s
                          AND password_hash = crypt(%s, password_hash)
                        """,
                        (login, password),
                    )
                    row = cursor.fetchone()
        except DBError:
            raise
        if row is None:
            raise AuthError("Неверный логин или пароль.")
        return row[0]
