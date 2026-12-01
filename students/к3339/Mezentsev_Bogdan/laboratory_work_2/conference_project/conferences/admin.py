from django.contrib import admin

from django.contrib import admin

from .models import Conference, PresentationRegistration, Review, Topic


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Conference)
class ConferenceAdmin(admin.ModelAdmin):
    list_display = ("title", "location", "start_date", "end_date")
    search_fields = ("title", "location")
    filter_horizontal = ("topics",)


@admin.register(PresentationRegistration)
class PresentationRegistrationAdmin(admin.ModelAdmin):
    list_display = (
        "author",
        "conference",
        "presentation_title",
        "result",
        "created_at",
    )
    list_filter = ("result", "conference")
    list_editable = ("result",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("author", "conference", "rating", "created_at")
