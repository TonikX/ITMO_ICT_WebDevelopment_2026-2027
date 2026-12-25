from rest_framework import status
from rest_framework.generics import DestroyAPIView, ListAPIView, RetrieveAPIView, UpdateAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Skill, Warrior
from .serializers import (
    SkillSerializer, WarriorDetailSerializer, WarriorProfessionSerializer, WarriorSerializer,
    WarriorSkillSerializer,
)


class SkillView(APIView):
    def get(self, request):
        skills = Skill.objects.all()
        return Response(SkillSerializer(skills, many=True).data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class WarriorProfessionListView(ListAPIView):
    # select_related делает JOIN, поэтому запрос к базе один
    queryset = Warrior.objects.select_related("profession")
    serializer_class = WarriorProfessionSerializer


class WarriorSkillListView(ListAPIView):
    queryset = Warrior.objects.prefetch_related("skill")
    serializer_class = WarriorSkillSerializer


class WarriorDetailView(RetrieveAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorDetailSerializer


class WarriorDeleteView(DestroyAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer


class WarriorUpdateView(UpdateAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer
