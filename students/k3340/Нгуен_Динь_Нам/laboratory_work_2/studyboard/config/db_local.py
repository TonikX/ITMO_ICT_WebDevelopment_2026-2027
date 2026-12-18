import os

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "tstudy_db",
        "USER": "postgres",
        "PASSWORD": os.environ["TSTUDY_DB_PASSWORD"],
        "HOST": "127.0.0.1",
        "PORT": "5432",
    }
}