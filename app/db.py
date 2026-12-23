import psycopg

from config import DB_HOST, DB_PORT, DB_NAME
from config_local import DB_USER, DB_PASSWORD


class DBError(Exception):
    """Ошибка работы с базой данных."""
    pass

class DB:

    def __init__(self):
        self.connection_params = {
            "host": DB_HOST,
            "port": DB_PORT,
            "dbname": DB_NAME,
            "user": DB_USER,
            "password": DB_PASSWORD
        }

    def connect(self):
        """Подключение к PostgreSQL."""
        try:
            connection = psycopg.connect(
                **self.connection_params
            )
            connection.execute("SET search_path TO furniture, public")

            return connection

        except psycopg.Error as error:
            raise DBError(
                f"Ошибка подключения к базе данных: {error}"
            ) from error

    def test_connection(self):
        """Проверка подключения к базе."""
        try:
            with self.connect() as connection:
                with connection.cursor() as cursor:

                    cursor.execute(
                        "SELECT current_database();"
                    )

                    result = cursor.fetchone()

                    return result[0]

        except psycopg.Error as error:
            raise DBError(
                f"Ошибка выполнения запроса: {error}"
            ) from error
