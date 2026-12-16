from django.contrib import admin
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import (
    Classroom, Enrollment, Lesson, Quarter, QuarterGrade, SchoolClass,
    Student, Subject, Teacher, TeachingAssignment, lock_school_data,
)


class SchoolAdmin(admin.ModelAdmin):
    @transaction.atomic
    def changeform_view(self, request, *args, **kwargs):
        if request.method == "POST":
            lock_school_data()
        return super().changeform_view(request, *args, **kwargs)

    @transaction.atomic
    def delete_queryset(self, request, queryset):
        lock_school_data()
        for obj in queryset:
            obj.delete()


@admin.register(Teacher)
class TeacherAdmin(SchoolAdmin):
    list_display = ("last_name", "first_name", "qualification", "role", "assigned_classroom")
    search_fields = ("last_name", "first_name", "patronymic")

    def get_deleted_objects(self, objs, request):
        deleted, counts, permissions, protected = super().get_deleted_objects(objs, request)
        for teacher in objs:
            try:
                teacher.validate_deletion()
            except ValidationError as error:
                protected.extend(error.messages)
        return deleted, counts, permissions, protected


@admin.register(Student)
class StudentAdmin(SchoolAdmin):
    list_display = ("last_name", "first_name", "sex")
    search_fields = ("last_name", "first_name")
    list_filter = ("sex",)


@admin.register(Lesson)
class LessonAdmin(SchoolAdmin):
    list_display = ("teaching_assignment", "weekday", "lesson_number", "classroom", "actual_teacher")
    list_filter = ("teaching_assignment__quarter", "weekday", "classroom")


@admin.register(QuarterGrade)
class QuarterGradeAdmin(SchoolAdmin):
    list_display = ("enrollment", "teaching_assignment", "value")
    list_filter = ("teaching_assignment__quarter", "teaching_assignment__school_class", "value")


for model in (Classroom, Subject, SchoolClass, Quarter, TeachingAssignment, Enrollment):
    admin.site.register(model, SchoolAdmin)
