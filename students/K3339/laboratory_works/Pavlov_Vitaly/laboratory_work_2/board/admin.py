from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Homework, Subject, Submission, User


class CustomUserAdmin(UserAdmin):
    list_display = ["username", "last_name", "first_name", "school_class", "is_staff"]

    # стандартные блоки полей пользователя + наш блок с классом
    fieldsets = list(UserAdmin.fieldsets)
    fieldsets.append(("Школа", {"fields": ["school_class"]}))


class HomeworkAdmin(admin.ModelAdmin):
    list_display = ["title", "subject", "teacher", "issue_date", "deadline"]
    list_filter = ["subject"]


class SubmissionAdmin(admin.ModelAdmin):
    list_display = ["homework", "student", "submitted_at", "grade"]
    # оценку можно поставить прямо в списке работ
    list_editable = ["grade"]
    list_filter = ["homework__subject", "grade"]


admin.site.register(User, CustomUserAdmin)
admin.site.register(Homework, HomeworkAdmin)
admin.site.register(Submission, SubmissionAdmin)
admin.site.register(Subject)
