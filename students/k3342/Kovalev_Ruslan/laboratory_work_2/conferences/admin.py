from django.contrib import admin
from .models import Topic, Conference, Registration, Review


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Conference)
class ConferenceAdmin(admin.ModelAdmin):
    list_display = ('title', 'location', 'start_date', 'end_date')
    list_filter = ('topics', 'start_date')
    search_fields = ('title', 'location', 'description')
    filter_horizontal = ('topics',)


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ('author', 'conference', 'talk_title', 'publication_status', 'created_at')
    list_filter = ('publication_status', 'conference')
    list_editable = ('publication_status',)
    search_fields = ('talk_title', 'author__username', 'conference__title')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('conference', 'author', 'rating', 'conference_start_date', 'conference_end_date', 'created_at')
    list_filter = ('rating', 'conference')
    search_fields = ('text', 'author__username', 'conference__title')