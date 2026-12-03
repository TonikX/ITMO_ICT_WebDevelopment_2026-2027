from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils import timezone

from .models import SchoolClass, Subject, Submission, Task, User


@admin.register(User)
class BoardUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Учёба", {"fields": ("school_class",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Учёба", {"fields": ("first_name", "last_name", "school_class")}),)
    list_display = ("username", "last_name", "first_name", "school_class", "is_staff")
    list_filter = ("is_staff", "school_class")


@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "subject", "teacher", "school_class", "issued_at", "due_at", "late_penalty")
    list_filter = ("school_class", "subject")
    search_fields = ("title", "text")
    list_select_related = ("subject", "teacher", "school_class")

    def get_queryset(self, request):
        objects = super().get_queryset(request)
        return objects if request.user.is_superuser else objects.filter(teacher=request.user)

    def get_readonly_fields(self, request, obj=None):
        fields = [] if request.user.is_superuser else ["teacher"]
        if obj and obj.submissions.exists():
            fields.extend(["school_class", "issued_at", "due_at", "late_penalty"])
        return fields

    def save_model(self, request, obj, form, change):
        if not change and not request.user.is_superuser:
            obj.teacher = request.user
        obj.full_clean()
        super().save_model(request, obj, form, change)


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ("student", "task", "submitted_at", "mark", "final_mark", "graded_by")
    list_filter = ("task__school_class", "task__subject")
    list_select_related = ("student", "task", "task__subject", "graded_by")
    search_fields = ("student__last_name", "student__username", "task__title")
    readonly_fields = ("student", "task", "answer", "submitted_at", "graded_by", "graded_at", "final_mark")

    def get_queryset(self, request):
        return super().get_queryset(request).visible_to(request.user)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        obj.graded_by = request.user if obj.mark is not None else None
        obj.graded_at = timezone.now() if obj.mark is not None else None
        obj.full_clean()
        super().save_model(request, obj, form, change)


admin.site.site_header = "Учебная доска"
admin.site.site_title = "Учебная доска"
admin.site.index_title = "Управление учебными данными"
