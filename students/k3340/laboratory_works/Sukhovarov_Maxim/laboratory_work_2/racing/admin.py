from django.contrib import admin
from .models import Race, Registration, Result, Comment


@admin.register(Race)
class RaceAdmin(admin.ModelAdmin):
    list_display = ["title", "date", "location", "discipline", "status"]
    list_filter = ["status", "discipline", "date"]
    search_fields = ["title", "location"]


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ["full_name", "race", "team", "car_class", "owner"]
    list_filter = ["race", "car_class"]
    search_fields = ["full_name", "team", "owner__username"]


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = [
        "registration",
        "run_number",
        "run_date",
        "position",
        "elapsed",
        "note",
    ]
    list_filter = ["registration__race", "run_number", "run_date"]
    search_fields = ["registration__full_name", "registration__race__title"]
    autocomplete_fields = ["registration"]


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ["author", "race", "run_date", "kind", "rating", "created_at"]
    list_filter = ["kind", "rating", "race"]
    search_fields = ["text", "author__username"]
