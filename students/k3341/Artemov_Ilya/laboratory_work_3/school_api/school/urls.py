from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .analytics import (
    ClassroomCountsView, ClassStudentCountsView, LessonLookupView,
    SimilarTeachersView, SubjectTeacherCountsView,
)
from .views import (
    ClassroomViewSet, EnrollmentViewSet, LessonViewSet, QuarterGradeViewSet,
    QuarterViewSet, SchoolClassViewSet, StudentViewSet, SubjectViewSet,
    TeacherViewSet, TeachingAssignmentViewSet,
)

router = DefaultRouter()
router.register("classrooms", ClassroomViewSet)
router.register("teachers", TeacherViewSet)
router.register("subjects", SubjectViewSet)
router.register("classes", SchoolClassViewSet)
router.register("quarters", QuarterViewSet)
router.register("students", StudentViewSet)
router.register("teaching-assignments", TeachingAssignmentViewSet)
router.register("enrollments", EnrollmentViewSet)
router.register("lessons", LessonViewSet)
router.register("grades", QuarterGradeViewSet)

urlpatterns = [
    path("analytics/lesson/", LessonLookupView.as_view(), name="lesson-lookup"),
    path("analytics/subject-teachers/", SubjectTeacherCountsView.as_view(), name="subject-teacher-counts"),
    path("analytics/similar-teachers/", SimilarTeachersView.as_view(), name="similar-teachers"),
    path("analytics/class-students/", ClassStudentCountsView.as_view(), name="class-student-counts"),
    path("analytics/classrooms/", ClassroomCountsView.as_view(), name="classroom-counts"),
    path("", include(router.urls)),
]
