from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profession, Skill, Warrior
from .serializers import (
    AbilitySerializer,
    ProfessionSerializer,
    SkillSerializer,
    WarriorDetailSerializer,
    WarriorProfessionSerializer,
    WarriorSerializer,
    WarriorSkillsSerializer,
)


class SkillView(APIView):
    def get(self, request):
        skills = Skill.objects.order_by('id')
        return Response(SkillSerializer(skills, many=True).data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)


class AbilityCreate(generics.CreateAPIView):
    serializer_class = AbilitySerializer


class ProfessionList(generics.ListCreateAPIView):
    queryset = Profession.objects.order_by('id')
    serializer_class = ProfessionSerializer


class WarriorList(generics.ListCreateAPIView):
    queryset = Warrior.objects.order_by('id')
    serializer_class = WarriorSerializer


class WarriorProfessions(generics.ListAPIView):
    queryset = Warrior.objects.select_related('profession').order_by('id')
    serializer_class = WarriorProfessionSerializer


class WarriorSkills(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related('abilities__skill').order_by('id')
    serializer_class = WarriorSkillsSerializer


class WarriorDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warrior.objects.select_related('profession').prefetch_related('abilities__skill')

    def get_serializer_class(self):
        return WarriorDetailSerializer if self.request.method == 'GET' else WarriorSerializer
