from django.db import models


class PostgresCharField(models.CharField):
    """Строковое поле с заданным типом PostgreSQL (CHAR или перечисление)."""

    def __init__(self, *args, sql_type, **kwargs):
        self.sql_type = sql_type
        super().__init__(*args, **kwargs)

    def get_internal_type(self):
        return "PostgresCharField"

    def db_type(self, connection):
        return self.sql_type

    def deconstruct(self):
        name, path, args, kwargs = super().deconstruct()
        kwargs["sql_type"] = self.sql_type
        return name, path, args, kwargs
