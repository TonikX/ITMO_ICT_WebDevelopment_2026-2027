from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Warrior, Skill, Profession, SkillOfWarrior
from .serializers import (
    SkillSerializer, ProfessionSerializer, WarriorSerializer,
    WarriorProfessionSerializer, WarriorSkillsSerializer, WarriorDetailSerializer,
    SkillLinkSerializer,
)


class SkillListCreate(generics.ListCreateAPIView):
    queryset = Skill.objects.order_by('id')
    serializer_class = SkillSerializer


class ProfessionListCreate(generics.ListCreateAPIView):
    queryset = Profession.objects.order_by('id')
    serializer_class = ProfessionSerializer


class WarriorListCreate(APIView):
    def get(self, request):
        serializer = WarriorSerializer(Warrior.objects.order_by('id'), many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = WarriorSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class WarriorProfessionList(generics.ListAPIView):
    queryset = Warrior.objects.select_related('profession').order_by('id')
    serializer_class = WarriorProfessionSerializer


class WarriorSkillList(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related('skill_links__skill').order_by('id')
    serializer_class = WarriorSkillsSerializer


class WarriorDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warrior.objects.select_related('profession').prefetch_related('skill_links__skill')
    serializer_class = WarriorSerializer

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return WarriorDetailSerializer
        return WarriorSerializer


class SkillLinkListCreate(generics.ListCreateAPIView):
    queryset = SkillOfWarrior.objects.order_by('id')
    serializer_class = SkillLinkSerializer


class SkillLinkDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = SkillOfWarrior.objects.all()
    serializer_class = SkillLinkSerializer
