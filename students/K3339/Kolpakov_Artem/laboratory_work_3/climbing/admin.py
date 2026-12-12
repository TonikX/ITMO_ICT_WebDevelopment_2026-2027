from django.contrib import admin

from .models import Ascent, AscentParticipant, Climber, Club, Mountain


@admin.register(Club)
class ClubAdmin(admin.ModelAdmin):
    list_display = ["name", "country", "city", "contact_person", "email", "phone"]
    search_fields = ["name", "city"]


@admin.register(Climber)
class ClimberAdmin(admin.ModelAdmin):
    list_display = ["full_name", "club", "address"]
    search_fields = ["full_name"]
    list_filter = ["club"]


@admin.register(Mountain)
class MountainAdmin(admin.ModelAdmin):
    list_display = ["name", "elevation_m", "country", "region"]
    search_fields = ["name"]


class ParticipantInline(admin.TabularInline):
    model = AscentParticipant
    extra = 1


@admin.register(Ascent)
class AscentAdmin(admin.ModelAdmin):
    list_display = ["id", "mountain", "planned_start_at", "actual_start_at", "actual_end_at", "group_success"]
    list_filter = ["mountain", "group_success"]
    inlines = [ParticipantInline]


@admin.register(AscentParticipant)
class AscentParticipantAdmin(admin.ModelAdmin):
    list_display = ["ascent", "climber", "is_successful", "incident_type"]
    list_filter = ["is_successful"]
