"""Одна транзакция на операцию администратора, включая все проверки связей."""

from functools import wraps

from django.db import connection, transaction


def hotel_transaction(func):
    @wraps(func)
    def wrapped(*args, **kwargs):
        with transaction.atomic():
            # Общий lock для небольшого отеля: исключает гонки проверок вместимости,
            # совместных проживаний и расписания, включая Django Admin.
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_advisory_xact_lock(%s)", [730301])
            return func(*args, **kwargs)

    return wrapped
