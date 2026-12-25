from django.contrib import admin
from .models import Hall, Author, Book, BookAuthor, Reader, ReaderHallPeriod, StockMovement, Loan
admin.site.register([Hall, Author, Book, BookAuthor])


class JournalAdmin(admin.ModelAdmin):
    def has_add_permission(self, request): return False

    def has_change_permission(self, request, obj=None): return False

    def has_delete_permission(self, request, obj=None): return False

admin.site.register([Reader, ReaderHallPeriod, StockMovement, Loan], JournalAdmin)
