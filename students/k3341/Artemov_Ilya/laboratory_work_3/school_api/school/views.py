from django.core.exceptions import ValidationError as ModelValidationError
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.http import HttpResponse
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import (
    Classroom, Enrollment, Lesson, Quarter, QuarterGrade, SchoolClass,
    Student, Subject, Teacher, TeachingAssignment, lock_school_data,
)
from .queries import parse_query, resolve_quarter, validate_class_quarter
from .reports import build_performance, render_performance_pdf
from .serializers import (
    AssignmentReadSerializer, ClassroomSerializer, EnrollmentReadSerializer, EnrollmentSerializer,
    LessonSerializer, QuarterGradeSerializer, QuarterQuerySerializer, QuarterSerializer,
    SchoolClassSerializer, StudentSerializer, SubjectSerializer, TeacherSerializer,
    TeachingAssignmentSerializer,
)


class SchoolViewSet(viewsets.ModelViewSet):
    @transaction.atomic
    def create(self, request, *args, **kwargs):
        lock_school_data()
        return super().create(request, *args, **kwargs)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        lock_school_data()
        return super().update(request, *args, **kwargs)

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        lock_school_data()
        return super().destroy(request, *args, **kwargs)

    def handle_exception(self, error):
        if isinstance(error, ModelValidationError):
            detail = error.message_dict if hasattr(error, "message_dict") else error.messages
            error = serializers.ValidationError(detail)
        elif isinstance(error, ProtectedError):
            error = serializers.ValidationError({"detail": "На запись ссылаются другие объекты. Сначала измените или удалите эти связи."})
        elif isinstance(error, IntegrityError):
            error = serializers.ValidationError({"detail": "Нарушено ограничение целостности базы данных."})
        return super().handle_exception(error)


class ClassroomViewSet(SchoolViewSet):
    queryset = Classroom.objects.all()
    serializer_class = ClassroomSerializer


class TeacherViewSet(SchoolViewSet):
    queryset = Teacher.objects.select_related("assigned_classroom")
    serializer_class = TeacherSerializer

    @action(detail=True, methods=["get"])
    def subjects(self, request, pk=None):
        teacher = self.get_object()
        quarter = resolve_quarter(parse_query(QuarterQuerySerializer, request))
        assignments = teacher.teaching_assignments.filter(quarter=quarter).select_related(
            "subject", "school_class", "teacher",
        )
        subjects = teacher.subjects.filter(teaching_assignments__teacher=teacher,
                                          teaching_assignments__quarter=quarter).distinct()
        return Response({
            "teacher": TeacherSerializer(teacher).data,
            "quarter": QuarterSerializer(quarter).data,
            "subjects": SubjectSerializer(subjects, many=True).data,
            "assignments": AssignmentReadSerializer(assignments, many=True).data,
        })


class SubjectViewSet(SchoolViewSet):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer


class SchoolClassViewSet(SchoolViewSet):
    queryset = SchoolClass.objects.select_related("class_teacher")
    serializer_class = SchoolClassSerializer

    @action(detail=True, methods=["get"])
    def students(self, request, pk=None):
        school_class = self.get_object()
        quarter = resolve_quarter(parse_query(QuarterQuerySerializer, request))
        validate_class_quarter(school_class, quarter)
        enrollments = school_class.enrollments.filter(quarter=quarter).select_related("student")
        return Response({
            "school_class": SchoolClassSerializer(school_class).data,
            "quarter": QuarterSerializer(quarter).data,
            "enrollments": EnrollmentReadSerializer(enrollments, many=True).data,
        })

    @transaction.atomic
    def performance_data(self, request):
        lock_school_data()
        school_class = self.get_object()
        quarter = resolve_quarter(parse_query(QuarterQuerySerializer, request))
        validate_class_quarter(school_class, quarter)
        return build_performance(school_class, quarter)

    @action(detail=True, methods=["get"])
    def performance(self, request, pk=None):
        return Response(self.performance_data(request))

    @action(detail=True, methods=["get"], url_path="performance/pdf")
    def performance_pdf(self, request, pk=None):
        data = self.performance_data(request)
        document = render_performance_pdf(data)
        response = HttpResponse(document, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="class-{pk}-quarter-{data["quarter"]["id"]}.pdf"'
        return response


class QuarterViewSet(SchoolViewSet):
    queryset = Quarter.objects.all()
    serializer_class = QuarterSerializer


class StudentViewSet(SchoolViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer


class TeachingAssignmentViewSet(SchoolViewSet):
    queryset = TeachingAssignment.objects.select_related("school_class", "subject", "quarter", "teacher")
    serializer_class = TeachingAssignmentSerializer


class EnrollmentViewSet(SchoolViewSet):
    queryset = Enrollment.objects.select_related("student", "school_class", "quarter")
    serializer_class = EnrollmentSerializer


class LessonViewSet(SchoolViewSet):
    queryset = Lesson.objects.select_related(
        "teaching_assignment__school_class", "teaching_assignment__quarter",
        "teaching_assignment__teacher", "actual_teacher", "classroom",
    )
    serializer_class = LessonSerializer


class QuarterGradeViewSet(SchoolViewSet):
    queryset = QuarterGrade.objects.select_related(
        "enrollment__school_class", "enrollment__quarter", "teaching_assignment__school_class",
        "teaching_assignment__quarter",
    )
    serializer_class = QuarterGradeSerializer
