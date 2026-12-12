from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profession, Skill, SkillOfWarrior, Warrior
from .serializers import (
    ProfessionSerializer, SkillOfWarriorSerializer, SkillSerializer,
    WarriorDetailSerializer, WarriorProfessionSerializer, WarriorSerializer,
    WarriorSkillSerializer,
)


class SkillAPIView(APIView):
    """Задание: просмотр и добавление скилов через APIView."""

    def get(self, request):
        skills = Skill.objects.order_by("id")
        return Response(SkillSerializer(skills, many=True).data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ProfessionListCreateView(generics.ListCreateAPIView):
    queryset = Profession.objects.order_by("id")
    serializer_class = ProfessionSerializer


class WarriorListCreateView(generics.ListCreateAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer


class WarriorProfessionListView(generics.ListAPIView):
    queryset = Warrior.objects.select_related("profession")
    serializer_class = WarriorProfessionSerializer


class WarriorSkillListView(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related("warrior_skills__skill")
    serializer_class = WarriorSkillSerializer


class WarriorDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warrior.objects.select_related("profession").prefetch_related("warrior_skills__skill")
    serializer_class = WarriorDetailSerializer


class WarriorSkillCreateView(generics.ListCreateAPIView):
    queryset = SkillOfWarrior.objects.select_related("skill").order_by("id")
    serializer_class = SkillOfWarriorSerializer
