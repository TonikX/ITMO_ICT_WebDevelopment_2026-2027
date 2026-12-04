import csv
from datetime import timedelta
from decimal import Decimal

from django.db import IntegrityError, transaction
from django.db.models import Avg, Count, Prefetch, Q
from django.db.models.deletion import ProtectedError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import BasePermission
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from . import models, serializers


class CanManageSchool(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.has_perm("school.manage_school")


class SchoolViewSet(ModelViewSet):
    permission_classes = [CanManageSchool]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError as exc:
            raise ValidationError("Сначала удалите связанные записи.") from exc


class AcademicYearViewSet(SchoolViewSet):
    queryset = models.AcademicYear.objects.order_by("start_date", "pk")
    serializer_class = serializers.AcademicYearSerializer


class QuarterViewSet(SchoolViewSet):
    queryset = models.Quarter.objects.order_by("academic_year", "number")
    serializer_class = serializers.QuarterSerializer


class ClassroomViewSet(SchoolViewSet):
    queryset = models.Classroom.objects.order_by("number")
    serializer_class = serializers.ClassroomSerializer


class TeacherViewSet(SchoolViewSet):
    queryset = models.Teacher.objects.filter(dismissed_on__isnull=True).order_by("last_name", "first_name", "pk")
    serializer_class = serializers.TeacherSerializer

    def perform_destroy(self, instance):
        instance.dismissed_on = timezone.localdate()
        instance.save(update_fields=["dismissed_on"])

    @action(detail=True)
    def subjects(self, request, pk=None):
        teacher = self.get_object()
        assignments = teacher.assignments.order_by("start_date", "pk")
        subjects = models.Subject.objects.filter(assignments__teacher=teacher).distinct().order_by("name")
        subjects = subjects.prefetch_related(Prefetch("assignments", queryset=assignments, to_attr="teacher_assignments"))
        return Response({
            "teacher": self.get_serializer(teacher).data,
            "subjects": serializers.TeacherSubjectSerializer(subjects, many=True).data,
        })


class SubjectViewSet(SchoolViewSet):
    queryset = models.Subject.objects.order_by("name")
    serializer_class = serializers.SubjectSerializer


class SchoolClassViewSet(SchoolViewSet):
    queryset = models.SchoolClass.objects.order_by("academic_year", "name")
    serializer_class = serializers.SchoolClassSerializer

    @action(detail=True)
    def students(self, request, pk=None):
        school_class = self.get_object()
        school_class.active_students = school_class.students.filter(withdrawn_on__isnull=True).order_by(
            "last_name", "first_name", "pk",
        )
        return Response(serializers.ClassStudentsSerializer(school_class).data)


class StudentViewSet(SchoolViewSet):
    queryset = models.Student.objects.filter(withdrawn_on__isnull=True).order_by("last_name", "first_name", "pk")
    serializer_class = serializers.StudentSerializer

    def perform_destroy(self, instance):
        instance.withdrawn_on = timezone.localdate()
        instance.save(update_fields=["withdrawn_on"])


class TeachingAssignmentViewSet(SchoolViewSet):
    queryset = models.TeachingAssignment.objects.order_by("start_date", "pk")
    serializer_class = serializers.TeachingAssignmentSerializer


class LessonViewSet(SchoolViewSet):
    queryset = models.Lesson.objects.order_by("date", "lesson_number", "pk")
    serializer_class = serializers.LessonSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    def perform_create(self, serializer):
        try:
            with transaction.atomic():
                serializer.save()
        except IntegrityError as exc:
            if exc.__cause__.diag.constraint_name not in {"unique_classroom_slot", "unique_teacher_slot"}:
                raise
            raise ValidationError("На это время уже занят преподаватель или кабинет.") from exc

    perform_update = perform_create


class QuarterGradeViewSet(SchoolViewSet):
    queryset = models.QuarterGrade.objects.order_by("quarter", "student", "subject")
    serializer_class = serializers.QuarterGradeSerializer


def query_params(request, serializer_class):
    serializer = serializer_class(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


def active_assignments(day):
    return models.TeachingAssignment.objects.filter(start_date__lte=day, end_date__gte=day).filter(
        Q(teacher__dismissed_on__isnull=True) | Q(teacher__dismissed_on__gt=day),
    )


@api_view(["GET"])
@permission_classes([CanManageSchool])
def subject_at_slot(request):
    params = query_params(request, serializers.ScheduleQuerySerializer)
    week_of = params["week_of"]
    day = week_of + timedelta(days=params["weekday"] - week_of.isoweekday())
    lessons = models.Lesson.objects.select_related("teaching_assignment__subject").exclude(
        status=models.Lesson.Status.CANCELLED,
    )
    lesson = get_object_or_404(
        lessons, teaching_assignment__school_class=params["class_id"], date=day,
        lesson_number=params["lesson_number"],
    )
    return Response({
        "lesson": serializers.LessonSerializer(lesson).data,
        "subject": serializers.SubjectSerializer(lesson.teaching_assignment.subject).data,
    })


@api_view(["GET"])
@permission_classes([CanManageSchool])
def teacher_counts(request):
    params = query_params(request, serializers.AnalyticsDateSerializer)
    day = params.get("date", timezone.localdate())
    rows = models.Subject.objects.annotate(
        teacher_count=Count(
            "assignments__teacher", filter=Q(assignments__in=active_assignments(day)), distinct=True,
        ),
    ).order_by("name").values("id", "name", "teacher_count")
    return Response(list(rows))


@api_view(["GET"])
@permission_classes([CanManageSchool])
def similar_teachers(request):
    params = query_params(request, serializers.SimilarTeachersQuerySerializer)
    assignments = active_assignments(params.get("date", timezone.localdate()))
    computer_science = assignments.filter(school_class=params["class_id"], subject__name__iexact="Информатика")
    teacher_ids = computer_science.values("teacher_id")
    if not teacher_ids.exists():
        return Response({"detail": "На эту дату учитель информатики не назначен."}, status=status.HTTP_404_NOT_FOUND)
    subject_ids = assignments.filter(teacher_id__in=teacher_ids).values("subject_id")
    other_ids = assignments.filter(subject_id__in=subject_ids).exclude(teacher_id__in=teacher_ids).values("teacher_id")
    teachers = models.Teacher.objects.filter(pk__in=other_ids).order_by("last_name", "first_name", "pk")
    return Response(serializers.TeacherSerializer(teachers, many=True).data)


@api_view(["GET"])
@permission_classes([CanManageSchool])
def class_composition(request):
    rows = models.SchoolClass.objects.annotate(
        boys=Count("students", filter=Q(students__sex=models.Student.Sex.MALE, students__withdrawn_on__isnull=True)),
        girls=Count("students", filter=Q(students__sex=models.Student.Sex.FEMALE, students__withdrawn_on__isnull=True)),
    ).order_by("academic_year", "name").values("id", "name", "academic_year_id", "boys", "girls")
    return Response(list(rows))


@api_view(["GET"])
@permission_classes([CanManageSchool])
def classroom_counts(request):
    counts = dict(models.Classroom.objects.values("category").annotate(total=Count("pk")).values_list("category", "total"))
    return Response({category: counts.get(category, 0) for category in models.Classroom.Category.values})


def rounded(value):
    return float(round(Decimal(str(value)), 2)) if value is not None else None


def class_report_data(school_class, quarter):
    students = school_class.students.filter(
        Q(withdrawn_on__isnull=True) | Q(withdrawn_on__gte=quarter.start_date),
    ).order_by("last_name", "first_name", "pk")
    grades = models.QuarterGrade.objects.filter(student__in=students, quarter=quarter)
    taught_subjects = school_class.assignments.filter(
        start_date__lte=quarter.end_date, end_date__gte=quarter.start_date,
    ).values("subject_id")
    subjects = models.Subject.objects.filter(
        Q(pk__in=taught_subjects) | Q(pk__in=grades.values("subject_id")),
    ).order_by("name")
    averages = dict(grades.values("subject_id").annotate(average=Avg("value")).values_list("subject_id", "average"))
    marks = {
        (student_id, subject_id): value
        for student_id, subject_id, value in grades.values_list("student_id", "subject_id", "value")
    }
    subject_rows = [
        {"id": subject.pk, "name": subject.name, "average": rounded(averages.get(subject.pk))}
        for subject in subjects
    ]
    student_rows = [
        {
            "id": student.pk,
            "name": str(student),
            "grades": [marks.get((student.pk, subject["id"])) for subject in subject_rows],
        }
        for student in students
    ]
    return {
        "class": school_class.name, "academic_year": school_class.academic_year.name,
        "quarter": quarter.number, "homeroom_teacher": str(school_class.homeroom_teacher),
        "student_count": len(student_rows), "class_average": rounded(grades.aggregate(average=Avg("value"))["average"]),
        "subjects": subject_rows, "students": student_rows,
    }


@api_view(["GET"])
@permission_classes([CanManageSchool])
def class_report(request, download=False):
    params = query_params(request, serializers.ClassReportQuerySerializer)
    report = class_report_data(params["class_id"], params["quarter_id"])
    if not download:
        return Response(report)

    response = HttpResponse("\ufeff", content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="class-report.csv"'
    writer = csv.writer(response, delimiter=";")
    writer.writerow(["Класс", report["class"], "Учебный год", report["academic_year"], "Четверть", report["quarter"]])
    writer.writerow(["Классный руководитель", report["homeroom_teacher"]])
    writer.writerow(["Количество учеников", report["student_count"], "Средний балл класса", report["class_average"]])
    writer.writerow(["Ученик", *(subject["name"] for subject in report["subjects"])])
    for student in report["students"]:
        grades = [value if value is not None else "Не выставлена" for value in student["grades"]]
        writer.writerow([student["name"], *grades])
    writer.writerow(["Средний балл по предмету", *(subject["average"] for subject in report["subjects"])])
    return response
