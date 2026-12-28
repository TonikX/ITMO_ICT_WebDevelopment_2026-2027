from django.urls import path
from rest_framework import generics
from rest_framework.permissions import AllowAny

from .models import Profession, Skill, Warrior
from .serializers import (
    ProfessionSerializer,
    SkillSerializer,
    WarriorDetailSerializer,
    WarriorProfessionSerializer,
    WarriorSkillsSerializer,
    WarriorWriteSerializer,
)


class PracticeEndpoint:
    permission_classes = [AllowAny]
    pagination_class = None


class SkillListCreate(PracticeEndpoint, generics.ListCreateAPIView):
    queryset = Skill.objects.order_by("pk")
    serializer_class = SkillSerializer


class ProfessionListCreate(PracticeEndpoint, generics.ListCreateAPIView):
    queryset = Profession.objects.order_by("pk")
    serializer_class = ProfessionSerializer


class WarriorListCreate(PracticeEndpoint, generics.ListCreateAPIView):
    queryset = Warrior.objects.select_related("profession")
    serializer_class = WarriorProfessionSerializer

    def get_serializer_class(self):
        return WarriorWriteSerializer if self.request.method == "POST" else self.serializer_class


class WarriorSkillsList(PracticeEndpoint, generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related("skill_levels__skill")
    serializer_class = WarriorSkillsSerializer


class WarriorDetail(PracticeEndpoint, generics.RetrieveUpdateDestroyAPIView):
    serializer_class = WarriorDetailSerializer

    def get_queryset(self):
        queryset = Warrior.objects.all()
        if self.request.method in {"PUT", "PATCH", "DELETE"}:
            return queryset.select_for_update()
        return queryset.select_related("profession").prefetch_related("skill_levels__skill")

    def get_serializer_class(self):
        if self.request.method in {"PUT", "PATCH"}:
            return WarriorWriteSerializer
        return self.serializer_class


urlpatterns = [
    path("skills/", SkillListCreate.as_view()),
    path("professions/", ProfessionListCreate.as_view()),
    path("warriors/", WarriorListCreate.as_view()),
    path("warriors/skills/", WarriorSkillsList.as_view()),
    path("warriors/<int:pk>/", WarriorDetail.as_view()),
]
