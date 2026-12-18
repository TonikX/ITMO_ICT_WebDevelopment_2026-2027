from django.db.models import Prefetch
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profession, Skill, SkillOfWarrior, Warrior
from .serializers import (
    ProfessionCreateSerializer,
    ProfessionSerializer,
    SkillSerializer,
    WarriorDetailSerializer,
    WarriorProfessionSerializer,
    WarriorSerializer,
    WarriorSkillsSerializer,
    WarriorUpdateSerializer,
)


class WarriorAPIView(APIView):
    def get(self, request):
        warriors = Warrior.objects.order_by("pk").prefetch_related("skill")
        return Response({"Warriors": WarriorSerializer(warriors, many=True).data})


class ProfessionCreateView(APIView):
    def post(self, request):
        serializer = ProfessionCreateSerializer(data=request.data.get("profession"))
        serializer.is_valid(raise_exception=True)
        profession = serializer.save()
        return Response(
            ProfessionSerializer(profession).data, status=status.HTTP_201_CREATED,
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


class WarriorListAPIView(generics.ListAPIView):
    queryset = Warrior.objects.order_by("pk").prefetch_related("skill")
    serializer_class = WarriorSerializer


class ProfessionCreateAPIView(generics.CreateAPIView):
    queryset = Profession.objects.all()
    serializer_class = ProfessionSerializer


class WarriorProfessionListAPIView(generics.ListAPIView):
    queryset = (
        Warrior.objects.select_related("profession")
        .prefetch_related("skill")
        .order_by("pk")
    )
    serializer_class = WarriorProfessionSerializer


warrior_skills = Prefetch(
    "skillofwarrior_set", queryset=SkillOfWarrior.objects.select_related("skill"),
)


class WarriorSkillsListAPIView(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related(warrior_skills).order_by("pk")
    serializer_class = WarriorSkillsSerializer


class WarriorDetailAPIView(generics.RetrieveAPIView):
    queryset = Warrior.objects.select_related("profession").prefetch_related(warrior_skills)
    serializer_class = WarriorDetailSerializer


class WarriorDeleteAPIView(generics.DestroyAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer


class WarriorUpdateAPIView(generics.UpdateAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorUpdateSerializer
