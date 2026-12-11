from django.contrib import admin
from django.utils import timezone
from .models import Assignment, Subject, Submission

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ["name", "description"]
    search_fields = ["name"]

@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "subject",
        "teacher",
        "issued_at",
        "deadline",
    ]
    list_filter = ["subject", "teacher"]
    search_fields = ["title", "description"]
    list_select_related = ["subject", "teacher"]

    def get_changeform_initial_data(self, request):
        initial = super().get_changeform_initial_data(request)
        initial["teacher"] = request.user.pk
        return initial

@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = [
        "student",
        "assignment",
        "submitted_at",
        "grade",
        "graded_by",
        "graded_at",
    ]
    list_filter = ["assignment__subject", "grade"]
    search_fields = [
        "student__username",
        "student__first_name",
        "student__last_name",
        "assignment__title",
    ]
    list_select_related = [
        "student",
        "assignment",
        "graded_by",
    ]
    readonly_fields = [
        "assignment",
        "student",
        "answer",
        "submitted_at",
        "graded_by",
        "graded_at",
    ]
    fields = [
        "assignment",
        "student",
        "answer",
        "submitted_at",
        "grade",
        "feedback",
        "graded_by",
        "graded_at",
    ]

    def has_add_permission(self, request):
        return False

    def save_model(self, request, obj, form, change):
        if obj.grade is not None:
            obj.graded_by = request.user
            obj.graded_at = timezone.now()
        else:
            obj.graded_by = None
            obj.graded_at = None

        super().save_model(request, obj, form, change)