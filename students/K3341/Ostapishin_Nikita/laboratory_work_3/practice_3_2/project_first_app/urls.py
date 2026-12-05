from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .api import SkillListCreate, WarriorViewSet

router = DefaultRouter()
router.register("warriors", WarriorViewSet)

urlpatterns = [
    path("api/skills/", SkillListCreate.as_view()),
    path("api/", include(router.urls)),
]
