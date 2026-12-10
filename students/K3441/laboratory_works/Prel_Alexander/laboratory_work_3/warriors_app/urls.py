from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SkillAPIView, SkillDetail, ProfessionViewSet, WarriorViewSet

router = DefaultRouter()
router.register("professions", ProfessionViewSet, basename="profession")
router.register("warriors", WarriorViewSet, basename="warrior")
urlpatterns = [
    path("skills/", SkillAPIView.as_view(), name="skill-list"),
    path("skills/<int:pk>/", SkillDetail.as_view(), name="skill-detail"),
    path("", include(router.urls)),
]
