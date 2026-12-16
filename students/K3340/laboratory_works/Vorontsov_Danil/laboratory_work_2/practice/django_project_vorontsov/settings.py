from airboard.settings import *

INSTALLED_APPS = [app for app in INSTALLED_APPS if app != "flights"] + ["practice.project_first_app"]
ROOT_URLCONF = "practice.django_project_vorontsov.urls"
AUTH_USER_MODEL = "project_first_app.CarOwner"
DATABASES["default"]["NAME"] = os.getenv("PRACTICE_DB", "lab2_practice")
