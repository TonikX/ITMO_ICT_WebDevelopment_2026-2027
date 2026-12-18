from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Warrior, Profession, Skill, SkillOfWarrior
from .serializers import (WarriorSerializer, ProfessionSerializer, SkillSerializer, SkillOfWarriorSerializer,
                          WarriorProfessionSerializer, WarriorSkillsSerializer, WarriorNestedSerializer)


class SkillAPIView(APIView):
    def get(self, request):
        return Response(SkillSerializer(Skill.objects.order_by('id'), many=True).data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ProfessionListCreateView(generics.ListCreateAPIView):
    queryset = Profession.objects.order_by('id')
    serializer_class = ProfessionSerializer


class SkillOfWarriorListCreateView(generics.ListCreateAPIView):
    queryset = SkillOfWarrior.objects.order_by('id')
    serializer_class = SkillOfWarriorSerializer


class SkillOfWarriorDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SkillOfWarrior.objects.all()
    serializer_class = SkillOfWarriorSerializer


class WarriorListCreateView(generics.ListCreateAPIView):
    queryset = Warrior.objects.order_by('id')
    serializer_class = WarriorSerializer


class WarriorProfessionListView(generics.ListAPIView):
    queryset = Warrior.objects.select_related('profession').order_by('id')
    serializer_class = WarriorProfessionSerializer


class WarriorSkillsListView(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related('skill').order_by('id')
    serializer_class = WarriorSkillsSerializer


class WarriorDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warrior.objects.select_related('profession').prefetch_related('skill', 'warrior_skills')

    def get_serializer_class(self):
        if self.request.method in ('GET', 'HEAD'):
            return WarriorNestedSerializer
        return WarriorSerializer
