from django.contrib import admin
from .models import Race, Entry, Result, Review


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ("entry", "heat", "seconds", "place")
    list_filter = ("entry__race", "heat")


admin.site.register([Race, Entry, Review])
