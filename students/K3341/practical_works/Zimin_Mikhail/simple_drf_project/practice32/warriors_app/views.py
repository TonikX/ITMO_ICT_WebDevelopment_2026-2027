from django.db.models import Prefetch
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Skill, SkillOfWarrior, Warrior
from .serializers import (
    SkillSerializer,
    WarriorDetailSerializer,
    WarriorEditSerializer,
    WarriorProfessionSerializer,
    WarriorSkillsSerializer,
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


class WarriorProfessionListView(generics.ListAPIView):
    serializer_class = WarriorProfessionSerializer
    queryset = Warrior.objects.select_related("profession").order_by("pk")


class WarriorSkillsListView(generics.ListAPIView):
    serializer_class = WarriorSkillsSerializer
    queryset = Warrior.objects.prefetch_related(
        Prefetch("skill_levels", queryset=SkillOfWarrior.objects.select_related("skill").order_by("pk"))
    ).order_by("pk")


class WarriorDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warrior.objects.select_related("profession").prefetch_related(
        Prefetch("skill_levels", queryset=SkillOfWarrior.objects.select_related("skill").order_by("pk"))
    )

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return WarriorEditSerializer
        return WarriorDetailSerializer
