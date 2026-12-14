from django.contrib import admin

from .models import Author, Book, BookAuthor, BookCopy, CopyRoomHistory, Loan, Reader, ReaderRoomHistory, ReadingRoom


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    search_fields = ["full_name"]


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ["title", "book_code", "publication_year", "publisher"]
    search_fields = ["title", "book_code", "authors__full_name"]

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ReadingRoom)
class ReadingRoomAdmin(admin.ModelAdmin):
    list_display = ["room_number", "name", "capacity"]

    def has_delete_permission(self, request, obj=None):
        return False


class HistoryAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register([BookAuthor, BookCopy, Loan, Reader, ReaderRoomHistory, CopyRoomHistory], HistoryAdmin)
