from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Assignment, SchoolClass, Subject, Submission, User


@admin.register(User)
class SchoolUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Обучение", {"fields": ("school_class",)}),)
    list_display = UserAdmin.list_display + ("school_class",)
    list_filter = UserAdmin.list_filter + ("school_class",)


admin.site.register(SchoolClass)
admin.site.register(Subject)


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ("title", "subject", "school_class", "teacher", "issued_on", "due_on")
    list_filter = ("school_class", "subject")
    search_fields = ("title", "description")
    date_hierarchy = "issued_on"


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ("assignment", "student", "submitted_at", "grade")
    list_filter = ("assignment__school_class", "grade")
    search_fields = ("assignment__title", "student__username", "student__last_name")
    readonly_fields = ("assignment", "student", "answer", "submitted_at")

    def get_queryset(self, request):
        queryset = super().get_queryset(request).select_related("assignment", "student")
        if request.user.is_superuser:
            return queryset
        return queryset.filter(assignment__teacher=request.user)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser and super().has_delete_permission(request, obj)

    def save_model(self, request, obj, form, change):
        obj.save(update_fields=["grade"])


admin.site.site_header = "Доска домашних заданий · администрирование"
