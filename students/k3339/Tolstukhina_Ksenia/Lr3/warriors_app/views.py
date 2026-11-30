from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Warrior, Skill, Profession
from .serializers import WarriorSerializer, SkillSerializer, ProfessionSerializer, WarriorNestedSerializer


# 1. Вывод полной информации о всех воинах и их профессиях и скилах
class WarriorListAPIView(generics.ListAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorNestedSerializer


# 2. Вывод полной информации о воине (по id)
class WarriorDetailAPIView(generics.RetrieveAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorNestedSerializer


# 3. Удаление воина по id
class WarriorDestroyAPIView(generics.DestroyAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer


# 4. Редактирование информации о воине
class WarriorUpdateAPIView(generics.UpdateAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer


# 5. CRUD для скилов
class SkillListCreateAPIView(generics.ListCreateAPIView):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer


class SkillRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer
