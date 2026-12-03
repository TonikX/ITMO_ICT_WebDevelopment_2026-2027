from django.apps import AppConfig


class OwnersAppConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "owners_app"
    verbose_name = "Автовладельцы и автомобили"
