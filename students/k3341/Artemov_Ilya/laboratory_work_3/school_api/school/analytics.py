from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Classroom, Lesson, SchoolClass, Subject, Teacher, TeachingAssignment
from .queries import parse_query, resolve_quarter, validate_class_quarter
from .serializers import (
    ClassQuarterQuerySerializer, LessonReadSerializer, QuarterQuerySerializer,
    QuarterSerializer, ScheduleQuerySerializer, SubjectSerializer, TeacherSerializer,
)


class LessonLookupView(APIView):
    def get(self, request):
        params = parse_query(ScheduleQuerySerializer, request)
        quarter = resolve_quarter(params)
        validate_class_quarter(params["school_class"], quarter)
        lesson = get_object_or_404(
            Lesson.objects.select_related(
                "classroom", "actual_teacher", "teaching_assignment__school_class",
                "teaching_assignment__subject", "teaching_assignment__teacher",
            ),
            teaching_assignment__school_class=params["school_class"],
            teaching_assignment__quarter=quarter,
            weekday=params["weekday"], lesson_number=params["lesson_number"],
        )
        return Response(LessonReadSerializer(lesson).data)


class SubjectTeacherCountsView(APIView):
    def get(self, request):
        quarter = resolve_quarter(parse_query(QuarterQuerySerializer, request))
        subjects = Subject.objects.annotate(teacher_count=Count(
            "teaching_assignments__teacher_id",
            filter=Q(teaching_assignments__quarter=quarter), distinct=True,
        ))
        return Response({
            "quarter": QuarterSerializer(quarter).data,
            "subjects": [{"id": subject.pk, "name": subject.name, "teacher_count": subject.teacher_count}
                         for subject in subjects],
        })


class SimilarTeachersView(APIView):
    def get(self, request):
        params = parse_query(ClassQuarterQuerySerializer, request)
        quarter = resolve_quarter(params)
        validate_class_quarter(params["school_class"], quarter)
        subject_ids = Subject.matching_ids("Информатика")
        if not subject_ids:
            raise ValidationError({"subject": 'В справочнике нет предмета "Информатика".'})
        assignment = get_object_or_404(
            TeachingAssignment.objects.select_related("teacher"),
            school_class=params["school_class"], quarter=quarter, subject_id__in=subject_ids,
        )
        if assignment.teacher is None:
            raise ValidationError({"teacher": "Учитель информатики для класса не назначен."})
        subjects = assignment.teacher.subjects.filter(
            teaching_assignments__teacher=assignment.teacher,
            teaching_assignments__quarter=quarter,
        ).distinct()
        subject_ids = list(subjects.values_list("pk", flat=True))
        teachers = Teacher.objects.exclude(pk=assignment.teacher_id).annotate(
            subject_count=Count("teaching_assignments__subject_id", distinct=True,
                                filter=Q(teaching_assignments__quarter=quarter)),
            matching_count=Count("teaching_assignments__subject_id", distinct=True, filter=Q(
                teaching_assignments__quarter=quarter, teaching_assignments__subject_id__in=subject_ids,
            )),
        ).filter(subject_count=len(subject_ids), matching_count=len(subject_ids))
        return Response({
            "quarter": QuarterSerializer(quarter).data,
            "source_teacher": TeacherSerializer(assignment.teacher).data,
            "subjects": SubjectSerializer(subjects, many=True).data,
            "teachers": TeacherSerializer(teachers, many=True).data,
        })


class ClassStudentCountsView(APIView):
    def get(self, request):
        quarter = resolve_quarter(parse_query(QuarterQuerySerializer, request))
        classes = SchoolClass.objects.filter(academic_year=quarter.academic_year).annotate(
            boys=Count("enrollments", distinct=True, filter=Q(
                enrollments__quarter=quarter, enrollments__student__sex="m",
            )),
            girls=Count("enrollments", distinct=True, filter=Q(
                enrollments__quarter=quarter, enrollments__student__sex="f",
            )),
        )
        return Response({
            "quarter": QuarterSerializer(quarter).data,
            "classes": [{"id": group.pk, "label": group.label, "boys": group.boys,
                         "girls": group.girls, "student_count": group.boys + group.girls}
                        for group in classes],
        })


class ClassroomCountsView(APIView):
    def get(self, request):
        return Response(Classroom.objects.aggregate(
            basic=Count("id", filter=Q(kind="basic")),
            profile=Count("id", filter=Q(kind="profile")),
            total=Count("id"),
        ))
