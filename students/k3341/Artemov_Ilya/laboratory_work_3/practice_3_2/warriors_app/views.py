from django.db.models import Prefetch
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Skill, SkillOfWarrior, Warrior
from .serializers import (
    SkillSerializer,
    WarriorDetailSerializer,
    WarriorProfessionSerializer,
    WarriorSkillsSerializer,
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


skills_prefetch = Prefetch("skill_links", queryset=SkillOfWarrior.objects.select_related("skill"))


class WarriorProfessionListView(generics.ListAPIView):
    queryset = Warrior.objects.select_related("profession").order_by("pk")
    serializer_class = WarriorProfessionSerializer


class WarriorSkillsListView(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related(skills_prefetch).order_by("pk")
    serializer_class = WarriorSkillsSerializer


class WarriorDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = WarriorDetailSerializer

    def get_queryset(self):
        warriors = Warrior.objects.select_related("profession")
        if self.request.method in ("GET", "HEAD"):
            return warriors.prefetch_related(skills_prefetch)
        return warriors
