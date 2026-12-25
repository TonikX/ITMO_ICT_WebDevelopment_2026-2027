from django.contrib import admin

from .models import (
    Conference,
    ConferenceReview,
    SpeakerRegistration,
    Topic,
    Venue,
)


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Venue)
class VenueAdmin(admin.ModelAdmin):
    list_display = ("name", "address")
    search_fields = ("name", "address")


@admin.register(Conference)
class ConferenceAdmin(admin.ModelAdmin):
    list_display = ("title", "start_date", "end_date", "venue", "is_published")
    list_filter = ("is_published", "topics", "start_date")
    search_fields = ("title", "description", "venue__name")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("topics",)


@admin.register(SpeakerRegistration)
class SpeakerRegistrationAdmin(admin.ModelAdmin):
    list_display = (
        "paper_title",
        "author",
        "conference",
        "recommended_for_publication",
        "registered_at",
    )
    list_filter = ("recommended_for_publication", "conference")
    search_fields = ("paper_title", "author__username", "author__last_name")
    readonly_fields = ("registered_at",)
    fields = (
        "conference",
        "author",
        "paper_title",
        "abstract",
        "affiliation",
        "registered_at",
        "recommended_for_publication",
        "administrator_note",
    )


@admin.register(ConferenceReview)
class ConferenceReviewAdmin(admin.ModelAdmin):
    list_display = ("conference", "author", "rating", "created_at")
    list_filter = ("rating", "conference")
    search_fields = ("conference__title", "author__username", "text")
    readonly_fields = (
        "conference_start_date",
        "conference_end_date",
        "created_at",
    )
