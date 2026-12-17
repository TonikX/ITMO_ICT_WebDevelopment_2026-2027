from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Skill, Warrior
from .serializers import (
    SkillSerializer,
    WarriorDetailSerializer,
    WarriorProfessionSerializer,
    WarriorSkillsSerializer,
)


class SkillAPIView(APIView):
    def get(self, request):
        skills = Skill.objects.order_by("id")
        serializer = SkillSerializer(skills, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class WarriorProfessionListAPIView(generics.ListAPIView):
    queryset = Warrior.objects.select_related("profession").order_by("id")
    serializer_class = WarriorProfessionSerializer


class WarriorSkillsListAPIView(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related("skill_levels__skill").order_by("id")
    serializer_class = WarriorSkillsSerializer


class WarriorDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warrior.objects.select_related("profession").prefetch_related(
        "skill_levels__skill",
    )
    serializer_class = WarriorDetailSerializer
