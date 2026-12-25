from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profession, Skill, Warrior
from .serializers import (
    ProfessionSerializer,
    SkillSerializer,
    WarriorProfessionSerializer,
    WarriorSerializer,
    WarriorSkillsSerializer,
)


class SkillAPIView(APIView):
    """Задание: GET и POST через APIView, как в руководстве."""

    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"skills": SkillSerializer(Skill.objects.order_by("id"), many=True).data})

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ProfessionCreateAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ProfessionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)


class ProfessionListCreateView(generics.ListCreateAPIView):
    permission_classes = [AllowAny]
    queryset = Profession.objects.order_by("id")
    serializer_class = ProfessionSerializer


class WarriorListCreateView(generics.ListCreateAPIView):
    permission_classes = [AllowAny]
    queryset = (
        Warrior.objects.select_related("profession")
        .prefetch_related("skill", "masteries__skill")
        .order_by("id")
    )
    serializer_class = WarriorSerializer


class WarriorDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [AllowAny]
    queryset = WarriorListCreateView.queryset
    serializer_class = WarriorSerializer


class WarriorProfessionView(generics.ListAPIView):
    permission_classes = [AllowAny]
    queryset = Warrior.objects.select_related("profession").order_by("id")
    serializer_class = WarriorProfessionSerializer


class WarriorSkillsView(generics.ListAPIView):
    permission_classes = [AllowAny]
    queryset = Warrior.objects.prefetch_related("skill", "masteries__skill").order_by("id")
    serializer_class = WarriorSkillsSerializer
