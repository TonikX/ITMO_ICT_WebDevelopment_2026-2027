from django.db.models import Prefetch
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profession, Skill, SkillOfWarrior, Warrior
from .serializers import (
    ProfessionSerializer, SkillSerializer, WarriorProfessionSerializer,
    WarriorSerializer, WarriorSkillsSerializer,
)


class SkillAPIView(APIView):
    def get(self, request):
        skills = Skill.objects.order_by("pk")
        return Response(SkillSerializer(skills, many=True).data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ProfessionListCreateView(generics.ListCreateAPIView):
    queryset = Profession.objects.order_by("pk")
    serializer_class = ProfessionSerializer


abilities = Prefetch("abilities", queryset=SkillOfWarrior.objects.select_related("skill"))
warriors = Warrior.objects.order_by("pk")


class WarriorProfessionListView(generics.ListAPIView):
    queryset = warriors.select_related("profession")
    serializer_class = WarriorProfessionSerializer


class WarriorSkillListView(generics.ListAPIView):
    queryset = warriors.prefetch_related(abilities)
    serializer_class = WarriorSkillsSerializer


class WarriorListCreateView(generics.ListCreateAPIView):
    queryset = warriors.select_related("profession").prefetch_related(abilities)
    serializer_class = WarriorSerializer


class WarriorDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = warriors.select_related("profession").prefetch_related(abilities)
    serializer_class = WarriorSerializer
