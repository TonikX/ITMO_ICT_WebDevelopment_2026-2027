from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Skill, Warrior
from .serializers import (SkillSerializer, WarriorProfessionSerializer,
                          WarriorSerializer, WarriorSkillsSerializer)


class SkillListCreate(APIView):
    def get(self, request):
        return Response(SkillSerializer(Skill.objects.order_by('id'), many=True).data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class WarriorListCreate(generics.ListCreateAPIView):
    queryset = Warrior.objects.select_related('profession').prefetch_related('skill_links__skill').order_by('id')
    serializer_class = WarriorSerializer


class WarriorDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warrior.objects.select_related('profession').prefetch_related('skill_links__skill')
    serializer_class = WarriorSerializer


class WarriorsWithProfessions(generics.ListAPIView):
    queryset = Warrior.objects.select_related('profession').order_by('id')
    serializer_class = WarriorProfessionSerializer


class WarriorsWithSkills(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related('skill_links__skill').order_by('id')
    serializer_class = WarriorSkillsSerializer
