from django.db.models import Q
from rest_framework import serializers

from . import models


class SchoolSerializer(serializers.ModelSerializer):
    def value(self, attrs, field):
        if field in attrs:
            return attrs[field]
        return getattr(self.instance, field, None)


class AcademicYearSerializer(SchoolSerializer):
    class Meta:
        model = models.AcademicYear
        fields = "__all__"

    def validate(self, attrs):
        if self.value(attrs, "start_date") > self.value(attrs, "end_date"):
            raise serializers.ValidationError({"end_date": "Дата окончания раньше даты начала."})
        return attrs


class QuarterSerializer(SchoolSerializer):
    class Meta:
        model = models.Quarter
        fields = "__all__"

    def validate(self, attrs):
        year = self.value(attrs, "academic_year")
        start = self.value(attrs, "start_date")
        end = self.value(attrs, "end_date")
        if not year.start_date <= start <= end <= year.end_date:
            raise serializers.ValidationError("Даты четверти должны идти по порядку и входить в учебный год.")
        return attrs


class ClassroomSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Classroom
        fields = "__all__"


class TeacherSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Teacher
        fields = "__all__"


class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Subject
        fields = "__all__"


class SchoolClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.SchoolClass
        fields = "__all__"


class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Student
        fields = "__all__"


class TeachingAssignmentSerializer(SchoolSerializer):
    class Meta:
        model = models.TeachingAssignment
        fields = "__all__"

    def validate(self, attrs):
        year = self.value(attrs, "school_class").academic_year
        start = self.value(attrs, "start_date")
        end = self.value(attrs, "end_date")
        if not year.start_date <= start <= end <= year.end_date:
            raise serializers.ValidationError("Даты нагрузки должны идти по порядку и входить в учебный год класса.")
        return attrs


class LessonSerializer(SchoolSerializer):
    class Meta:
        model = models.Lesson
        fields = "__all__"

    def validate(self, attrs):
        assignment = self.value(attrs, "teaching_assignment")
        day = self.value(attrs, "date")
        if not assignment.start_date <= day <= assignment.end_date:
            raise serializers.ValidationError({"date": "Дата урока должна входить в период учебной нагрузки."})
        if self.value(attrs, "status") == models.Lesson.Status.CANCELLED:
            return attrs

        # Блокировка класса удерживается до сохранения урока в LessonViewSet.
        models.SchoolClass.objects.select_for_update().get(pk=assignment.school_class_id)
        occupied = models.Lesson.objects.filter(
            date=day, lesson_number=self.value(attrs, "lesson_number"),
        ).exclude(status=models.Lesson.Status.CANCELLED)
        if self.instance is not None:
            occupied = occupied.exclude(pk=self.instance.pk)
        if occupied.filter(
            Q(teaching_assignment__school_class_id=assignment.school_class_id)
            | Q(actual_teacher=self.value(attrs, "actual_teacher"))
            | Q(classroom=self.value(attrs, "classroom"))
        ).exists():
            raise serializers.ValidationError("На это время уже занят класс, преподаватель или кабинет.")
        return attrs


class QuarterGradeSerializer(SchoolSerializer):
    class Meta:
        model = models.QuarterGrade
        fields = "__all__"

    def validate(self, attrs):
        student = self.value(attrs, "student")
        quarter = self.value(attrs, "quarter")
        if student.school_class.academic_year_id != quarter.academic_year_id:
            raise serializers.ValidationError({"quarter": "Четверть должна относиться к учебному году класса."})
        return attrs


class ClassStudentsSerializer(serializers.ModelSerializer):
    students = StudentSerializer(source="active_students", many=True)

    class Meta:
        model = models.SchoolClass
        fields = ["id", "name", "academic_year", "homeroom_teacher", "students"]


class TeacherSubjectSerializer(serializers.ModelSerializer):
    classes = TeachingAssignmentSerializer(source="teacher_assignments", many=True)

    class Meta:
        model = models.Subject
        fields = ["id", "name", "classes"]


class ScheduleQuerySerializer(serializers.Serializer):
    class_id = serializers.PrimaryKeyRelatedField(queryset=models.SchoolClass.objects.all())
    week_of = serializers.DateField()
    weekday = serializers.IntegerField(min_value=1, max_value=7)
    lesson_number = serializers.IntegerField(min_value=1)


class AnalyticsDateSerializer(serializers.Serializer):
    date = serializers.DateField(required=False)


class SimilarTeachersQuerySerializer(AnalyticsDateSerializer):
    class_id = serializers.PrimaryKeyRelatedField(queryset=models.SchoolClass.objects.all())


class ClassReportQuerySerializer(serializers.Serializer):
    class_id = serializers.PrimaryKeyRelatedField(queryset=models.SchoolClass.objects.all())
    quarter_id = serializers.PrimaryKeyRelatedField(queryset=models.Quarter.objects.all())

    def validate(self, attrs):
        if attrs["class_id"].academic_year_id != attrs["quarter_id"].academic_year_id:
            raise serializers.ValidationError({"quarter_id": "Четверть должна относиться к учебному году класса."})
        return attrs
