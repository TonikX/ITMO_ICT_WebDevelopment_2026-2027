from django.contrib import admin

from .models import (
    Author, Book, BookAuthor, BookCopy, BookLoan, CopyPlacement, Reader, ReaderPlacement, ReadingHall,
)

admin.site.site_header = "Библиотека"


class HistoryAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name")
    search_fields = ("full_name",)


@admin.register(ReadingHall)
class HallAdmin(admin.ModelAdmin):
    list_display = ("hall_number", "name", "capacity")
    search_fields = ("hall_number", "name")


class AuthorInline(admin.TabularInline):
    model = BookAuthor
    extra = 0
    min_num = 1
    validate_min = True


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("cipher", "title", "publisher", "publication_year", "section")
    search_fields = ("title", "cipher", "authors__full_name")
    list_filter = ("section",)
    inlines = [AuthorInline]


@admin.register(Reader)
class ReaderAdmin(HistoryAdmin):
    list_display = ("ticket_number", "last_name", "first_name", "registered_at", "excluded_at")
    search_fields = ("ticket_number", "last_name")
    list_filter = ("education", "excluded_at")


@admin.register(BookCopy)
class CopyAdmin(HistoryAdmin):
    list_display = ("inventory_number", "book", "acquired_at", "written_off_at")
    search_fields = ("inventory_number", "book__title")


@admin.register(BookLoan)
class LoanAdmin(HistoryAdmin):
    list_display = ("copy", "reader", "issued_at", "closed_at", "close_reason")
    list_filter = ("close_reason",)
    search_fields = ("copy__inventory_number", "reader__ticket_number")


@admin.register(CopyPlacement)
class CopyPlacementAdmin(HistoryAdmin):
    list_display = ("copy", "hall", "started_at", "ended_at")
    list_filter = ("hall",)


@admin.register(ReaderPlacement)
class ReaderPlacementAdmin(HistoryAdmin):
    list_display = ("reader", "hall", "started_at", "ended_at")
    list_filter = ("hall",)
