
from django.contrib import admin
from .models import (
    Team,
    Driver,
    Race,
    Heat,
    Registration,
    RaceResult,
    Comment
)


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'full_name',
        'user',
        'team',
        'experience',
        'driver_class'
    )
    list_filter = ('team', 'driver_class')
    search_fields = (
        'full_name',
        'user__username',
        'user__email'
    )


@admin.register(Race)
class RaceAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'date', 'location')
    list_filter = ('date', 'location')
    search_fields = ('name', 'location')


@admin.register(Heat)
class HeatAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'race',
        'number',
        'start_time',
        'description'
    )
    list_filter = ('race',)
    search_fields = ('race__name',)
    ordering = ('race', 'number')


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'driver',
        'race',
        'registration_date'
    )
    list_filter = ('race',)
    search_fields = (
        'driver__full_name',
        'race__name'
    )


@admin.register(RaceResult)
class RaceResultAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'registration',
        'heat',
        'lap_time',
        'place'
    )
    list_filter = ('heat', 'place')
    search_fields = (
        'registration__driver__full_name',
        'registration__race__name',
        'heat__race__name'
    )


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'race',
        'author',
        'comment_type',
        'rating',
        'created_at'
    )
    list_filter = ('comment_type', 'rating', 'created_at')
    search_fields = (
        'text',
        'author__username',
        'race__name'
    )
