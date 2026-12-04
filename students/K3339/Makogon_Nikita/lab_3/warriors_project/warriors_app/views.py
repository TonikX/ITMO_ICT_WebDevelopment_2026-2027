from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Warrior, Profession, Skill
from .serializers import (
    ProfessionSerializer,
    SkillSerializer,
    WarriorSerializer,
    WarriorProfessionSerializer,
    WarriorSkillSerializer,
    WarriorDetailSerializer,
)


# Задание 1: эндпоинты для скилов через APIView
class SkillAPIView(APIView):
    def get(self, request):
        skills = Skill.objects.all()
        serializer = SkillSerializer(skills, many=True)
        return Response({"Skills": serializer.data})


class SkillCreateView(APIView):
    def post(self, request):
        skill_data = request.data.get("skill", request.data)
        serializer = SkillSerializer(data=skill_data)
        serializer.is_valid(raise_exception=True)
        skill_saved = serializer.save()
        return Response(
            {"Success": f"Skill '{skill_saved.title}' created successfully."},
            status=status.HTTP_201_CREATED,
        )


# Профессии (создание из примера методички)
class ProfessionCreateView(APIView):
    def post(self, request):
        profession_data = request.data.get("profession", request.data)
        serializer = ProfessionSerializer(data=profession_data)
        serializer.is_valid(raise_exception=True)
        profession_saved = serializer.save()
        return Response(
            {"Success": f"Profession '{profession_saved.title}' created successfully."},
            status=status.HTTP_201_CREATED,
        )


# Задание 2: CRUD-эндпоинты для воинов через Generic-классы
class WarriorProfessionListAPIView(generics.ListAPIView):
    serializer_class = WarriorProfessionSerializer
    queryset = Warrior.objects.select_related("profession").all()


class WarriorSkillListAPIView(generics.ListAPIView):
    serializer_class = WarriorSkillSerializer
    queryset = Warrior.objects.prefetch_related("skill").all()


class WarriorDetailAPIView(generics.RetrieveAPIView):
    serializer_class = WarriorDetailSerializer
    queryset = Warrior.objects.select_related("profession").prefetch_related("skill").all()


class WarriorDeleteAPIView(generics.RetrieveDestroyAPIView):
    serializer_class = WarriorDetailSerializer
    queryset = Warrior.objects.all()


class WarriorUpdateAPIView(generics.RetrieveUpdateAPIView):
    serializer_class = WarriorSerializer
    queryset = Warrior.objects.all()