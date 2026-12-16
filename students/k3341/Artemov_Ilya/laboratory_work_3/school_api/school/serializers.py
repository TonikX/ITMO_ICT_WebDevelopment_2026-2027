from copy import copy

from django.core.exceptions import ValidationError as ModelValidationError
from rest_framework import serializers

from .models import (
    Classroom, Enrollment, Lesson, Quarter, QuarterGrade, SchoolClass,
    Student, Subject, Teacher, TeachingAssignment,
)


class ValidatedModelSerializer(serializers.ModelSerializer):
    def get_unique_together_validators(self):
        messages = {
            Enrollment: "Ученик уже зачислен в класс в этой четверти.",
            TeachingAssignment: "Этот предмет уже назначен классу в выбранной четверти.",
            QuarterGrade: "Оценка по этому предмету уже выставлена. Измените существующую оценку.",
            Quarter: "Такая четверть в этом учебном году уже есть.",
            SchoolClass: "Класс с таким обозначением уже существует в этом учебном году.",
        }
        validators = super().get_unique_together_validators()
        for validator in validators:
            if self.Meta.model in messages:
                validator.message = messages[self.Meta.model]
        return validators

    def validate(self, attrs):
        candidate = copy(self.instance) if self.instance else self.Meta.model()
        candidate._state = copy(candidate._state)
        candidate._state.fields_cache = candidate._state.fields_cache.copy()
        for field, value in attrs.items():
            setattr(candidate, field, value)
        try:
            candidate.full_clean()
        except ModelValidationError as error:
            detail = error.message_dict if hasattr(error, "message_dict") else error.messages
            raise serializers.ValidationError(detail) from error
        return attrs


class ClassroomSerializer(ValidatedModelSerializer):
    class Meta:
        model = Classroom
        fields = ("id", "number", "kind")


class TeacherSerializer(ValidatedModelSerializer):
    class Meta:
        model = Teacher
        fields = (
            "id", "last_name", "first_name", "patronymic", "qualification", "role", "assigned_classroom",
        )


class SubjectSerializer(ValidatedModelSerializer):
    class Meta:
        model = Subject
        fields = ("id", "name")


class SchoolClassSerializer(ValidatedModelSerializer):
    class Meta:
        model = SchoolClass
        fields = ("id", "label", "academic_year", "class_teacher")


class QuarterSerializer(ValidatedModelSerializer):
    class Meta:
        model = Quarter
        fields = ("id", "academic_year", "number", "starts_on", "ends_on")


class StudentSerializer(ValidatedModelSerializer):
    class Meta:
        model = Student
        fields = ("id", "last_name", "first_name", "sex")


class TeachingAssignmentSerializer(ValidatedModelSerializer):
    class Meta:
        model = TeachingAssignment
        fields = ("id", "school_class", "subject", "quarter", "teacher")


class EnrollmentSerializer(ValidatedModelSerializer):
    class Meta:
        model = Enrollment
        fields = ("id", "student", "school_class", "quarter")


class LessonSerializer(ValidatedModelSerializer):
    class Meta:
        model = Lesson
        fields = ("id", "teaching_assignment", "classroom", "actual_teacher", "weekday", "lesson_number")


class QuarterGradeSerializer(ValidatedModelSerializer):
    class Meta:
        model = QuarterGrade
        fields = ("id", "enrollment", "teaching_assignment", "value")


class StudentGradeReadSerializer(serializers.ModelSerializer):
    subject = SubjectSerializer(source="teaching_assignment.subject", read_only=True)
    quarter = QuarterSerializer(source="enrollment.quarter", read_only=True)

    class Meta:
        model = QuarterGrade
        fields = ("id", "subject", "quarter", "value")


class EnrollmentReadSerializer(serializers.ModelSerializer):
    student = StudentSerializer(read_only=True)

    class Meta:
        model = Enrollment
        fields = ("id", "student", "quarter")


class AssignmentReadSerializer(serializers.ModelSerializer):
    subject = SubjectSerializer(read_only=True)
    school_class = SchoolClassSerializer(read_only=True)
    teacher = TeacherSerializer(read_only=True)

    class Meta:
        model = TeachingAssignment
        fields = ("id", "school_class", "subject", "quarter", "teacher")


class LessonReadSerializer(serializers.ModelSerializer):
    teaching_assignment = AssignmentReadSerializer(read_only=True)
    classroom = ClassroomSerializer(read_only=True)
    actual_teacher = TeacherSerializer(read_only=True)
    effective_teacher = TeacherSerializer(read_only=True)

    class Meta:
        model = Lesson
        fields = (
            "id", "teaching_assignment", "classroom", "actual_teacher", "effective_teacher",
            "weekday", "lesson_number",
        )


class QuarterQuerySerializer(serializers.Serializer):
    quarter = serializers.PrimaryKeyRelatedField(queryset=Quarter.objects.all(), required=False)


class ClassQuarterQuerySerializer(QuarterQuerySerializer):
    school_class = serializers.PrimaryKeyRelatedField(queryset=SchoolClass.objects.all())


class ScheduleQuerySerializer(ClassQuarterQuerySerializer):
    weekday = serializers.IntegerField(min_value=1, max_value=7)
    lesson_number = serializers.IntegerField(min_value=1)
