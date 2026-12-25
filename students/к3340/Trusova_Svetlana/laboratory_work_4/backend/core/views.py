from django.http import JsonResponse
from django.db import connection, transaction, IntegrityError
from django.db.models import Count
from django.db.models.deletion import ProtectedError
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from . import serializers as ser
from .models import (Grade, Lesson, Room, Semester, Student, StudyGroup,
                     Subject, Teacher, TeacherSubject)
from .reports import excel, statements


class StaffRole(permissions.BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        roles = set(user.groups.values_list("name", flat=True))
        if request.method in permissions.SAFE_METHODS:
            return "dean" in roles or ("dispatcher" in roles and view.public_schedule)
        return view.editor in roles


class Resource(viewsets.ModelViewSet):
    permission_classes = [StaffRole]
    editor = "dean"
    public_schedule = True

    def dispatch(self, request, *args, **kwargs):
        if request.method in permissions.SAFE_METHODS:
            return super().dispatch(request, *args, **kwargs)
        try:
            with transaction.atomic():
                # Проверки по нескольким таблицам должны видеть предыдущую запись.
                if connection.vendor == "postgresql":
                    with connection.cursor() as cursor:
                        cursor.execute("SELECT pg_advisory_xact_lock(120032)")
                response = super().dispatch(request, *args, **kwargs)
                if response.status_code >= 400:
                    transaction.set_rollback(True)
                return response
        except ProtectedError:
            return JsonResponse({"detail": "Объект используется в связанных записях."}, status=409)
        except IntegrityError:
            return JsonResponse({"detail": "Нарушено ограничение целостности."}, status=409)


class Rooms(Resource):
    queryset = Room.objects.order_by("number")
    serializer_class = ser.RoomSerializer


class Subjects(Resource):
    queryset = Subject.objects.order_by("name")
    serializer_class = ser.SubjectSerializer


class Teachers(Resource):
    queryset = Teacher.objects.prefetch_related("subjects").order_by("last_name", "id")
    serializer_class = ser.TeacherSerializer


class Assignments(Resource):
    queryset = TeacherSubject.objects.order_by("pk")
    serializer_class = ser.AssignmentSerializer

    def perform_destroy(self, instance):
        ser.check_assignment(instance)
        instance.delete()


class Students(Resource):
    queryset = Student.objects.order_by("last_name", "first_name", "pk")
    serializer_class = ser.StudentSerializer
    public_schedule = False

    def perform_destroy(self, instance):
        if instance.grades.exists() and self.request.query_params.get("confirm") != "yes":
            raise ValidationError("Будут удалены оценки. Подтвердите через ?confirm=yes.")
        instance.delete()


class Groups(Resource):
    queryset = StudyGroup.objects.prefetch_related("students").order_by("code")
    serializer_class = ser.GroupSerializer

    def get_serializer(self, *args, **kwargs):
        result = super().get_serializer(*args, **kwargs)
        user = self.request.user
        if not (user.is_superuser or user.groups.filter(name="dean").exists()):
            getattr(result, "child", result).fields.pop("students", None)
        return result


class Semesters(Resource):
    queryset = Semester.objects.order_by("starts_on")
    serializer_class = ser.SemesterSerializer


class Lessons(Resource):
    queryset = Lesson.objects.select_related("room", "teacher", "subject").order_by(
        "semester", "weekday", "lesson_no", "group")
    serializer_class = ser.LessonSerializer
    editor = "dispatcher"

    def perform_destroy(self, instance):
        ser.check_last_lesson(instance)
        instance.delete()


class Grades(Resource):
    queryset = Grade.objects.order_by("semester", "student", "subject")
    serializer_class = ser.GradeSerializer
    public_schedule = False

    @action(detail=False, methods=["post"])
    def batch(self, request):
        serializer = ser.Batch(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(ser.GradeSerializer(serializer.save(), many=True).data)


class Queries(APIView):
    permission_classes = [StaffRole]
    public_schedule = False
    editor = "dean"
    kind = None
    schemas = {
        "slot": ser.SlotQuery, "teachers": ser.GroupQuery, "groups": ser.TeachingQuery,
        "day": ser.DayQuery, "counts": ser.CountQuery,
        "statement": ser.ReportQuery, "xlsx": ser.ReportQuery,
    }

    def get(self, request):
        schema = self.schemas[self.kind](data=request.query_params)
        schema.is_valid(raise_exception=True)
        data = schema.validated_data
        if self.kind == "counts":
            groups = StudyGroup.objects.all()
            if "group" in data:
                groups = groups.filter(pk=data["group"].pk)
            if "course" in data:
                groups = groups.filter(course=data["course"])
            return Response(list(groups.values("course").annotate(
                students=Count("students")).order_by("course")))
        if self.kind in ("statement", "xlsx"):
            reports = statements(**data)
            return excel(reports) if self.kind == "xlsx" else Response(list(reports))
        lessons = Lessons.queryset.filter(**data)
        if self.kind == "teachers":
            teachers = Teacher.objects.filter(lessons__in=lessons).order_by(
                "last_name", "pk").distinct().values("id", "last_name", "first_name")
            return Response(list(teachers))
        if self.kind == "groups":
            groups = StudyGroup.objects.filter(lessons__in=lessons).order_by(
                "code").distinct().values("id", "code", "course")
            return Response(list(groups))
        if self.kind == "slot":
            lesson = lessons.first()
            return Response(ser.LessonSerializer(lesson).data if lesson else {"lesson": None})
        return Response(ser.LessonSerializer(lessons, many=True).data)

