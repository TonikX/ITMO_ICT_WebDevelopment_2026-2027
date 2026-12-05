from django.contrib import admin
from .models import Subject, Classroom, Assignment, Submission

admin.site.register(Subject)
admin.site.register(Assignment)


@admin.register(Classroom)
class ClassroomAdmin(admin.ModelAdmin):
    filter_horizontal = ["students"]


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ["student", "assignment", "grade"]
