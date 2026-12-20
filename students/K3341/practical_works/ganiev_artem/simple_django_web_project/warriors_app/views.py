from django.db.models import Prefetch
from rest_framework import generics, status
from rest_framework.permissions import SAFE_METHODS, BasePermission
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profession, Skill, SkillOfWarrior, Warrior
from .serializers import (
    ProfessionSerializer,
    SkillSerializer,
    WarriorProfessionSerializer,
    WarriorSerializer,
    WarriorSkillSerializer,
)


class ReadOnlyUnlessStaff(BasePermission):
    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or (
            request.user.is_active and request.user.is_staff
        )


class SkillListCreate(APIView):
    permission_classes = [ReadOnlyUnlessStaff]

    def get(self, request):
        serializer = SkillSerializer(Skill.objects.order_by("pk"), many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ProfessionListCreate(generics.ListCreateAPIView):
    queryset = Profession.objects.order_by("pk")
    serializer_class = ProfessionSerializer
    permission_classes = [ReadOnlyUnlessStaff]


warriors_with_professions = Warrior.objects.select_related("profession").order_by("pk")
warriors_with_skills = Warrior.objects.order_by("pk").prefetch_related(
    Prefetch("skill_levels", queryset=SkillOfWarrior.objects.select_related("skill").order_by("pk"))
)


class WarriorListCreate(generics.ListCreateAPIView):
    queryset = warriors_with_skills.select_related("profession")
    serializer_class = WarriorSerializer
    permission_classes = [ReadOnlyUnlessStaff]


class WarriorDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = warriors_with_skills.select_related("profession")
    serializer_class = WarriorSerializer
    permission_classes = [ReadOnlyUnlessStaff]


class WarriorProfessions(generics.ListAPIView):
    queryset = warriors_with_professions
    serializer_class = WarriorProfessionSerializer


class WarriorSkills(generics.ListAPIView):
    queryset = warriors_with_skills
    serializer_class = WarriorSkillSerializer
