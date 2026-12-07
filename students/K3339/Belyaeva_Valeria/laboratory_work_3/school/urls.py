from django.urls import path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("academic-years", views.AcademicYearViewSet)
router.register("quarters", views.QuarterViewSet)
router.register("classrooms", views.ClassroomViewSet)
router.register("teachers", views.TeacherViewSet)
router.register("subjects", views.SubjectViewSet)
router.register("classes", views.SchoolClassViewSet)
router.register("students", views.StudentViewSet)
router.register("assignments", views.TeachingAssignmentViewSet)
router.register("lessons", views.LessonViewSet)
router.register("grades", views.QuarterGradeViewSet)

urlpatterns = [
    path("analytics/subject-at-slot/", views.subject_at_slot, name="subject-at-slot"),
    path("analytics/teacher-counts/", views.teacher_counts, name="teacher-counts"),
    path("analytics/similar-teachers/", views.similar_teachers, name="similar-teachers"),
    path("analytics/class-composition/", views.class_composition, name="class-composition"),
    path("analytics/classroom-counts/", views.classroom_counts, name="classroom-counts"),
    path("reports/class/", views.class_report, name="class-report"),
    path("reports/class.csv", views.class_report, {"download": True}, name="class-report-csv"),
    *router.urls,
]
