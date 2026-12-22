from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Skill, Warrior
from .serializers import (
    SkillSerializer,
    WarriorDetailSerializer,
    WarriorProfessionSerializer,
    WarriorSkillsSerializer,
    WarriorWriteSerializer,
)


class SkillListCreateView(APIView):
    def get(self, request):
        return Response(SkillSerializer(Skill.objects.all(), many=True).data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class WarriorProfessionListView(generics.ListAPIView):
    queryset = Warrior.objects.select_related("profession")
    serializer_class = WarriorProfessionSerializer


class WarriorSkillsListView(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related("skill_links__skill")
    serializer_class = WarriorSkillsSerializer


class WarriorDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warrior.objects.select_related("profession").prefetch_related(
        "skill_links__skill"
    )
    serializer_class = WarriorDetailSerializer

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return WarriorWriteSerializer
        return WarriorDetailSerializer
