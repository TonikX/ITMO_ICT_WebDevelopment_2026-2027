from rest_framework import generics, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profession, Skill, Warrior
from .serializers import (
    ProfessionSerializer,
    SkillSerializer,
    WarriorDetailSerializer,
    WarriorProfessionSerializer,
    WarriorSerializer,
    WarriorSkillsSerializer,
)


class SkillView(APIView):
    def get(self, request: Request) -> Response:
        data = SkillSerializer(Skill.objects.order_by("title"), many=True)
        return Response(data.data)

    def post(self, request: Request) -> Response:
        data = SkillSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        data.save()
        return Response(data.data, status=status.HTTP_201_CREATED)


class ProfessionView(generics.ListCreateAPIView):
    queryset = Profession.objects.order_by("title")
    serializer_class = ProfessionSerializer


class WarriorsWithProfessions(generics.ListAPIView):
    queryset = Warrior.objects.select_related("profession").order_by("id")
    serializer_class = WarriorProfessionSerializer


class WarriorsWithSkills(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related("abilities__skill").order_by("id")
    serializer_class = WarriorSkillsSerializer


class WarriorCard(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warrior.objects.select_related("profession").prefetch_related(
        "abilities__skill"
    )
    serializer_class = WarriorDetailSerializer


class CreateWarrior(generics.CreateAPIView):
    serializer_class = WarriorDetailSerializer


class FirstPage(PageNumberPagination):
    page_size = 20


class WarriorList(generics.ListAPIView):
    queryset = Warrior.objects.order_by("-pk")
    serializer_class = WarriorSerializer
    pagination_class = FirstPage
