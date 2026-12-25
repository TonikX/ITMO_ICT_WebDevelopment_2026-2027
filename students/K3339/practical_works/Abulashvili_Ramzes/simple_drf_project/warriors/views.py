from django.db.models import Prefetch
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profession, Skill, SkillOfWarrior, Warrior
from .serializers import (
    ProfessionSerializer,
    SkillAssignmentSerializer,
    SkillSerializer,
    WarriorDetailSerializer,
    WarriorProfessionSerializer,
    WarriorSerializer,
    WarriorSkillsSerializer,
)


class SkillAPIView(APIView):
    def get_serializer(self, *args, **kwargs):
        return SkillSerializer(*args, **kwargs)

    def get(self, request):
        skills = Skill.objects.order_by("pk")
        return Response(self.get_serializer(skills, many=True).data)

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ProfessionListCreate(generics.ListCreateAPIView):
    queryset = Profession.objects.order_by("pk")
    serializer_class = ProfessionSerializer


class SkillAssignmentListCreate(generics.ListCreateAPIView):
    queryset = SkillOfWarrior.objects.all()
    serializer_class = SkillAssignmentSerializer


class WarriorListCreate(generics.ListCreateAPIView):
    queryset = Warrior.objects.order_by("pk")
    serializer_class = WarriorSerializer


class WarriorProfessionList(generics.ListAPIView):
    queryset = Warrior.objects.select_related("profession").order_by("pk")
    serializer_class = WarriorProfessionSerializer


class WarriorSkillsList(generics.ListAPIView):
    queryset = Warrior.objects.order_by("pk").prefetch_related(
        Prefetch("skill_levels", queryset=SkillOfWarrior.objects.select_related("skill"))
    )
    serializer_class = WarriorSkillsSerializer


class WarriorDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warrior.objects.select_related("profession").prefetch_related(
        Prefetch("skill_levels", queryset=SkillOfWarrior.objects.select_related("skill"))
    )

    def get_serializer_class(self):
        if self.request.method == "GET":
            return WarriorDetailSerializer
        return WarriorSerializer
