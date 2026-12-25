from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Skill, Profession, Warrior, SkillOfWarrior
from .serializers import (SkillSerializer, ProfessionSerializer, WarriorProfessionSerializer,
    WarriorSkillsSerializer, WarriorDetailSerializer, WarriorWriteSerializer, AssignmentWriteSerializer)

# Задание 1: APIView — получение и создание навыков.
class SkillAPIView(APIView):
    def get(self, request):
        return Response(SkillSerializer(Skill.objects.all(), many=True).data)
    def post(self, request):
        serializer = SkillSerializer(data=request.data.get('skill', request.data))
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

# Задание 2: generic-классы.
class WarriorProfessions(generics.ListAPIView):
    queryset = Warrior.objects.select_related('profession')
    serializer_class = WarriorProfessionSerializer

class WarriorSkills(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related('assignments__skill')
    serializer_class = WarriorSkillsSerializer

class WarriorDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warrior.objects.select_related('profession').prefetch_related('assignments__skill')
    def get_serializer_class(self):
        if self.request.method in ['PUT','PATCH']:
            return WarriorWriteSerializer
        return WarriorDetailSerializer

class WarriorCreate(generics.CreateAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorWriteSerializer

class ProfessionList(generics.ListCreateAPIView):
    queryset = Profession.objects.all()
    serializer_class = ProfessionSerializer

class AssignmentList(generics.ListCreateAPIView):
    queryset = SkillOfWarrior.objects.all()
    serializer_class = AssignmentWriteSerializer
