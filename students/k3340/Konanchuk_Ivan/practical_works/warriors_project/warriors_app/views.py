from django.db.models import Prefetch
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Skill, SkillOfWarrior, Warrior
from .serializers import (
    ProfessionSerializer, SkillSerializer, WarriorProfessionSerializer, WarriorSerializer, WarriorSkillsSerializer,
)


class SkillList(APIView):
    def get(self, request):
        return Response(SkillSerializer(Skill.objects.order_by("pk"), many=True).data)


class SkillCreate(APIView):
    def post(self, request):
        data = request.data
        if isinstance(data, dict) and "skill" in data:
            data = data["skill"]
        serializer = SkillSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)


class ProfessionCreate(generics.CreateAPIView):
    serializer_class = ProfessionSerializer


class WarriorsWithProfessions(generics.ListAPIView):
    queryset = Warrior.objects.select_related("profession").order_by("pk")
    serializer_class = WarriorProfessionSerializer


learned_skills = Prefetch("warrior_skills", queryset=SkillOfWarrior.objects.select_related("skill").order_by("pk"))


class WarriorsWithSkills(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related(learned_skills).order_by("pk")
    serializer_class = WarriorSkillsSerializer


class WarriorCreate(generics.CreateAPIView):
    serializer_class = WarriorSerializer


class WarriorDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warrior.objects.select_related("profession").prefetch_related(learned_skills)
    serializer_class = WarriorSerializer
