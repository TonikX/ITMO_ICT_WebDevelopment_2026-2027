from django.contrib import admin

from .models import Author, Book, Copy, Hall, Issue, Reader, Registration


class BookAdmin(admin.ModelAdmin):
    list_display = ["title", "publisher", "year", "section", "cipher"]
    list_filter = ["section"]


class CopyAdmin(admin.ModelAdmin):
    list_display = ["inventory_number", "book", "hall", "acquired_date", "written_off_date"]
    list_filter = ["hall"]


class ReaderAdmin(admin.ModelAdmin):
    list_display = ["last_name", "first_name", "patronymic", "birth_date", "education", "has_degree"]


class RegistrationAdmin(admin.ModelAdmin):
    list_display = ["card_number", "reader", "hall", "date_start", "date_end"]
    list_filter = ["hall"]


class IssueAdmin(admin.ModelAdmin):
    list_display = ["copy", "reader", "issue_date", "return_date"]


admin.site.register(Author)
admin.site.register(Hall)
admin.site.register(Book, BookAdmin)
admin.site.register(Copy, CopyAdmin)
admin.site.register(Reader, ReaderAdmin)
admin.site.register(Registration, RegistrationAdmin)
admin.site.register(Issue, IssueAdmin)
