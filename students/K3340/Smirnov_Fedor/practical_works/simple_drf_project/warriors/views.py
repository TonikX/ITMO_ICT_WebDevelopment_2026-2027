from django.db.models import Prefetch
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profession, Skill, SkillOfWarrior, Warrior
from .serializers import (
    ProfessionSerializer, SkillSerializer, WarriorDetailSerializer,
    WarriorProfessionSerializer, WarriorSkillsSerializer,
)


class SkillListCreateView(APIView):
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


class WarriorListCreateView(generics.ListCreateAPIView):
    queryset = Warrior.objects.select_related("profession").prefetch_related("skills").order_by("pk")

    def get_serializer_class(self):
        if self.request.method == "POST":
            return WarriorDetailSerializer
        return WarriorProfessionSerializer


warriors_with_skills = Warrior.objects.prefetch_related(
    Prefetch("skill_links", queryset=SkillOfWarrior.objects.select_related("skill").order_by("skill_id"))
).order_by("pk")


class WarriorSkillsView(generics.ListAPIView):
    queryset = warriors_with_skills
    serializer_class = WarriorSkillsSerializer


class WarriorDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = warriors_with_skills.select_related("profession")
    serializer_class = WarriorDetailSerializer
