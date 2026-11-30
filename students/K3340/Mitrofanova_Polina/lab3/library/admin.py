from django.contrib import admin

from .models import (
    ReadingRoom,
    Book,
    BookHallAllocation,
    Reader,
    BookLoan,
    DailyLibrarySnapshot,
)

# Брендинг панели администратора вместо стандартного «Администрирование Django»
admin.site.site_header = "Библиотека имени Д. Кузнецова"
admin.site.site_title = "Библиотека имени Д. Кузнецова"
admin.site.index_title = "Панель управления библиотекой"


@admin.register(ReadingRoom)
class ReadingRoomAdmin(admin.ModelAdmin):
    list_display = ('number', 'name', 'capacity')
    search_fields = ('number', 'name')


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('cipher', 'title', 'authors', 'publisher', 'publication_year', 'section', 'write_off_date')
    list_filter = ('section', 'publication_year')
    search_fields = ('cipher', 'title', 'authors')


@admin.register(BookHallAllocation)
class BookHallAllocationAdmin(admin.ModelAdmin):
    list_display = ('book', 'reading_room', 'copies_count')
    list_filter = ('reading_room',)


@admin.register(Reader)
class ReaderAdmin(admin.ModelAdmin):
    list_display = (
        'ticket_number', 'full_name', 'reading_room',
        'education', 'has_academic_degree', 'registration_date', 'expulsion_date'
    )
    list_filter = ('reading_room', 'education', 'has_academic_degree')
    search_fields = ('ticket_number', 'full_name', 'passport_number')


@admin.register(BookLoan)
class BookLoanAdmin(admin.ModelAdmin):
    list_display = ('book', 'reader', 'reading_room', 'issue_date', 'return_date')
    list_filter = ('reading_room', 'issue_date', 'return_date')
    search_fields = ('book__title', 'book__cipher', 'reader__full_name', 'reader__ticket_number')


@admin.register(DailyLibrarySnapshot)
class DailyLibrarySnapshotAdmin(admin.ModelAdmin):
    list_display = ('date', 'reading_room', 'books_count', 'readers_count')
    list_filter = ('reading_room', 'date')