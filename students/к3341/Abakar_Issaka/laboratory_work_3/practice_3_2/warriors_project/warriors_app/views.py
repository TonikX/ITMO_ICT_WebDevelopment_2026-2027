from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Warrior, Profession, Skill
from .serializers import (
    WarriorSerializer, ProfessionCreateSerializer, SkillSerializer,
    WarriorProfessionSerializer, WarriorSkillSerializer,
    WarriorNestedSerializer, WarriorUpdateSerializer,
)


# ---------- 3. Представления на основе APIView ----------

class WarriorAPIView(APIView):
    def get(self, request):
        warriors = Warrior.objects.all()
        serializer = WarriorSerializer(warriors, many=True)
        return Response({"Warriors": serializer.data})


class ProfessionCreateView(APIView):
    def post(self, request):
        profession = request.data.get("profession")
        serializer = ProfessionCreateSerializer(data=profession)
        if serializer.is_valid(raise_exception=True):
            profession_saved = serializer.save()
        return Response(
            {"Success": "Profession '{}' created succesfully.".format(profession_saved.title)})


# Практическое задание: эндпоинты для скилов (метод APIView)

class SkillAPIView(APIView):
    def get(self, request):
        skills = Skill.objects.all()
        serializer = SkillSerializer(skills, many=True)
        return Response({"Skills": serializer.data})


class SkillCreateView(APIView):
    def post(self, request):
        skill = request.data.get("skill")
        serializer = SkillSerializer(data=skill)
        if serializer.is_valid(raise_exception=True):
            skill_saved = serializer.save()
        return Response(
            {"Success": "Skill '{}' created succesfully.".format(skill_saved.title)})


# ---------- 5. Generic-классы ----------

class WarriorListAPIView(generics.ListAPIView):
    serializer_class = WarriorSerializer
    queryset = Warrior.objects.all()


class ProfessionCreateAPIView(generics.CreateAPIView):
    serializer_class = ProfessionCreateSerializer
    queryset = Profession.objects.all()


# Практическое задание: CRUD-эндпоинты для воинов

class WarriorProfessionListAPIView(generics.ListAPIView):
    """Все воины и их профессии (в одном запросе)."""
    serializer_class = WarriorProfessionSerializer
    queryset = Warrior.objects.select_related("profession")


class WarriorSkillListAPIView(generics.ListAPIView):
    """Все воины и их умения (в одном запросе)."""
    serializer_class = WarriorSkillSerializer
    queryset = Warrior.objects.prefetch_related("skill")


class WarriorDetailAPIView(generics.RetrieveAPIView):
    """Один воин по id: профессия и умения."""
    serializer_class = WarriorNestedSerializer
    queryset = Warrior.objects.select_related("profession").prefetch_related("skill")


class WarriorDeleteAPIView(generics.DestroyAPIView):
    """Удаление воина по id."""
    queryset = Warrior.objects.all()


class WarriorUpdateAPIView(generics.UpdateAPIView):
    """Редактирование воина (PUT и PATCH)."""
    serializer_class = WarriorUpdateSerializer
    queryset = Warrior.objects.all()



class WarriorCreateAPIView(generics.CreateAPIView):
    """Создание воина (для формы во Vue)."""
    serializer_class = WarriorUpdateSerializer
    queryset = Warrior.objects.all()